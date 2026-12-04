// tapcap -- record one app's audio, and nothing else, to a WAV file.
//
// mau5home learns a song the first time it plays on this Mac, and that
// needs the song's audio.  A loopback driver (BlackHole) would do it, but
// it has to be installed with an admin password and the system output has
// to be rerouted through a Multi-Output Device, which breaks the volume
// keys.  macOS 14.2 added process taps: Core Audio hands over a copy of
// what one process is playing, before the output device and its volume,
// with nothing installed and nothing rerouted.  The first use asks for
// "System Audio Recording" permission.
//
//   tapcap out.wav [--bundle com.spotify.client] [--pid N] [--seconds S] [--mute]
//
// It writes 32-bit float stereo at the tap's own rate until SIGTERM,
// SIGINT or --seconds, then fixes the WAV header.  On stdout, one JSON
// object per line:
//   {"event":"started","rate":48000,"pids":[...]}
//   {"event":"first","host_ns":<CLOCK_UPTIME_RAW of the first sample>}
//   {"event":"level","peak":0.42,"frames":N}        about once a second
//   {"event":"done","frames":N,"peak":0.8}
// The first sample's time is what lets mau5home line the recording up
// against Spotify's own position for the track.
//
// --mute silences the tapped process while the tap exists: the tests use
// it so proving the tap works plays nothing out loud, and mau5home's learn
// queue holds one muting tap open across a whole run of songs.
// --discard writes nothing (pass any path): a tap that only mutes.

import Foundation
import CoreAudio
import AudioToolbox

setvbuf(stdout, nil, _IOLBF, 0)

func say(_ d: [String: Any]) {
    if let j = try? JSONSerialization.data(withJSONObject: d),
       let s = String(data: j, encoding: .utf8) {
        print(s)
    }
}

func fail(_ msg: String, _ code: Int32 = 1) -> Never {
    say(["event": "error", "message": msg])
    exit(code)
}

// ---- arguments -------------------------------------------------------
var args = Array(CommandLine.arguments.dropFirst())
guard let outPath = args.first, !outPath.hasPrefix("--") else {
    fail("usage: tapcap out.wav [--bundle id] [--pid N] [--seconds S] [--mute]", 2)
}
args.removeFirst()
var bundle = "com.spotify.client"
var wantPid: pid_t? = nil
var seconds: Double? = nil
var mute = false
var discard = false
var i = 0
while i < args.count {
    switch args[i] {
    case "--bundle": i += 1; bundle = args[i]
    case "--pid": i += 1; wantPid = pid_t(args[i])
    case "--seconds": i += 1; seconds = Double(args[i])
    case "--mute": mute = true
    case "--discard": discard = true
    default: fail("unknown argument \(args[i])", 2)
    }
    i += 1
}

// ---- property helpers ------------------------------------------------
func addr(_ sel: AudioObjectPropertySelector,
          _ scope: AudioObjectPropertyScope = kAudioObjectPropertyScopeGlobal)
    -> AudioObjectPropertyAddress {
    AudioObjectPropertyAddress(mSelector: sel, mScope: scope,
                               mElement: kAudioObjectPropertyElementMain)
}

func objectList(_ obj: AudioObjectID, _ sel: AudioObjectPropertySelector) -> [AudioObjectID] {
    var a = addr(sel)
    var size: UInt32 = 0
    guard AudioObjectGetPropertyDataSize(obj, &a, 0, nil, &size) == noErr, size > 0 else { return [] }
    var ids = [AudioObjectID](repeating: 0, count: Int(size) / MemoryLayout<AudioObjectID>.size)
    guard AudioObjectGetPropertyData(obj, &a, 0, nil, &size, &ids) == noErr else { return [] }
    return ids
}

func stringProp(_ obj: AudioObjectID, _ sel: AudioObjectPropertySelector) -> String? {
    var a = addr(sel)
    var size = UInt32(MemoryLayout<CFString?>.size)
    var s: Unmanaged<CFString>? = nil
    let err = withUnsafeMutablePointer(to: &s) {
        AudioObjectGetPropertyData(obj, &a, 0, nil, &size, $0)
    }
    guard err == noErr, let v = s else { return nil }
    return v.takeRetainedValue() as String
}

func pidProp(_ obj: AudioObjectID) -> pid_t {
    var a = addr(kAudioProcessPropertyPID)
    var size = UInt32(MemoryLayout<pid_t>.size)
    var p: pid_t = -1
    _ = AudioObjectGetPropertyData(obj, &a, 0, nil, &size, &p)
    return p
}

// ---- which processes -------------------------------------------------
// Spotify plays from more than one process on some versions, so every
// audio process whose bundle id starts with the one asked for is tapped
// together, as one stereo mixdown.
var procs: [AudioObjectID] = []
var pids: [Int32] = []
for p in objectList(AudioObjectID(kAudioObjectSystemObject), kAudioHardwarePropertyProcessObjectList) {
    let pid = pidProp(p)
    if let w = wantPid {
        if pid == w { procs.append(p); pids.append(pid) }
    } else if let b = stringProp(p, kAudioProcessPropertyBundleID), b.hasPrefix(bundle) {
        procs.append(p); pids.append(pid)
    }
}
if procs.isEmpty {
    fail(wantPid != nil ? "pid \(wantPid!) has no audio process object (is it playing?)"
                        : "no audio process for \(bundle) (is it running?)", 3)
}

// ---- the tap ---------------------------------------------------------
let tapDesc = CATapDescription(stereoMixdownOfProcesses: procs)
tapDesc.uuid = UUID()
tapDesc.isPrivate = true
tapDesc.name = "mau5home tap"
tapDesc.muteBehavior = mute ? .muted : .unmuted
var tapID = AudioObjectID(kAudioObjectUnknown)
var err = AudioHardwareCreateProcessTap(tapDesc, &tapID)
if err != noErr { fail("could not create the process tap (\(err))", 4) }

var fmt = AudioStreamBasicDescription()
var fsize = UInt32(MemoryLayout<AudioStreamBasicDescription>.size)
var fa = addr(kAudioTapPropertyFormat)
err = AudioObjectGetPropertyData(tapID, &fa, 0, nil, &fsize, &fmt)
if err != noErr { fail("could not read the tap's format (\(err))", 4) }
let channels = Int(fmt.mChannelsPerFrame)
let interleaved = (fmt.mFormatFlags & kAudioFormatFlagIsNonInterleaved) == 0
let tapRate = fmt.mSampleRate

// An aggregate device holding just the tap is what an IOProc can read
// from.  Private, so it never shows up in Sound settings.
var outDev = AudioObjectID(kAudioObjectUnknown)
var osize = UInt32(MemoryLayout<AudioObjectID>.size)
var oa = addr(kAudioHardwarePropertyDefaultSystemOutputDevice)
_ = AudioObjectGetPropertyData(AudioObjectID(kAudioObjectSystemObject), &oa, 0, nil, &osize, &outDev)
let outUID = stringProp(outDev, kAudioDevicePropertyDeviceUID) ?? ""
let aggUID = UUID().uuidString
var desc: [String: Any] = [
    kAudioAggregateDeviceNameKey: "mau5home tap",
    kAudioAggregateDeviceUIDKey: aggUID,
    kAudioAggregateDeviceIsPrivateKey: true,
    kAudioAggregateDeviceIsStackedKey: false,
    kAudioAggregateDeviceTapAutoStartKey: true,
    kAudioAggregateDeviceTapListKey: [[
        kAudioSubTapDriftCompensationKey: true,
        kAudioSubTapUIDKey: tapDesc.uuid.uuidString,
    ]],
]
if !outUID.isEmpty {
    desc[kAudioAggregateDeviceMainSubDeviceKey] = outUID
    desc[kAudioAggregateDeviceSubDeviceListKey] = [[kAudioSubDeviceUIDKey: outUID]]
}
var aggID = AudioObjectID(kAudioObjectUnknown)
err = AudioHardwareCreateAggregateDevice(desc as CFDictionary, &aggID)
if err != noErr {
    AudioHardwareDestroyProcessTap(tapID)
    fail("could not create the aggregate device (\(err))", 4)
}

// The rate the samples really arrive at is the aggregate device's, which
// follows the output device -- not the tap's own format.  With speakers
// at 44.1 kHz the tap still says 48 kHz, and a WAV labelled with that
// plays 9 % fast: a 248 s song came out as 228 s and was refused as
// unfinished.
var rate = tapRate
var nominal = Float64(0)
var nsize = UInt32(MemoryLayout<Float64>.size)
var na = addr(kAudioDevicePropertyNominalSampleRate)
if AudioObjectGetPropertyData(aggID, &na, 0, nil, &nsize, &nominal) == noErr, nominal > 0 {
    rate = nominal
}

// ---- the file --------------------------------------------------------
if !discard { FileManager.default.createFile(atPath: outPath, contents: nil) }
let fhOpt: FileHandle? = discard ? nil : FileHandle(forWritingAtPath: outPath)
if !discard && fhOpt == nil { fail("cannot write \(outPath)", 5) }

func le32(_ v: UInt32) -> Data { withUnsafeBytes(of: v.littleEndian) { Data($0) } }
func le16(_ v: UInt16) -> Data { withUnsafeBytes(of: v.littleEndian) { Data($0) } }
func header(frames: Int) -> Data {
    let ch = 2, bps = 32
    let dataBytes = UInt32(frames * ch * bps / 8)
    var h = Data()
    h += "RIFF".data(using: .ascii)!; h += le32(36 + dataBytes)
    h += "WAVE".data(using: .ascii)!
    h += "fmt ".data(using: .ascii)!; h += le32(16)
    h += le16(3)                                   // IEEE float
    h += le16(UInt16(ch)); h += le32(UInt32(rate))
    h += le32(UInt32(Int(rate) * ch * bps / 8)); h += le16(UInt16(ch * bps / 8))
    h += le16(UInt16(bps))
    h += "data".data(using: .ascii)!; h += le32(dataBytes)
    return h
}
fhOpt?.write(header(frames: 0))

var frames = 0
var peak: Float = 0
var windowPeak: Float = 0
var lastLevel = 0
var gotFirst = false
var lastNs: UInt64 = 0
var firstNs: UInt64 = 0
let q = DispatchQueue(label: "tapcap.io")
var tb = mach_timebase_info_data_t()
mach_timebase_info(&tb)

var procID: AudioDeviceIOProcID? = nil
err = AudioDeviceCreateIOProcIDWithBlock(&procID, aggID, q) { _, inData, inTime, _, _ in
    let abl = UnsafeMutableAudioBufferListPointer(UnsafeMutablePointer(mutating: inData))
    guard abl.count > 0, let p0 = abl[0].mData else { return }
    var n = 0
    var out: [Float]
    if interleaved || abl.count == 1 {
        let c = max(Int(abl[0].mNumberChannels), 1)
        n = Int(abl[0].mDataByteSize) / (MemoryLayout<Float>.size * c)
        let src = p0.assumingMemoryBound(to: Float.self)
        out = [Float](repeating: 0, count: n * 2)
        for f in 0..<n {
            out[2 * f] = src[f * c]
            out[2 * f + 1] = src[f * c + (c > 1 ? 1 : 0)]
        }
    } else {
        n = Int(abl[0].mDataByteSize) / MemoryLayout<Float>.size
        let l = p0.assumingMemoryBound(to: Float.self)
        let r = (abl[1].mData ?? p0).assumingMemoryBound(to: Float.self)
        out = [Float](repeating: 0, count: n * 2)
        for f in 0..<n { out[2 * f] = l[f]; out[2 * f + 1] = r[f] }
    }
    if n == 0 { return }
    // mHostTime is in mach ticks, the clock CLOCK_UPTIME_RAW counts.
    let ns = inTime.pointee.mHostTime / UInt64(tb.denom) * UInt64(tb.numer)
    if !gotFirst {
        gotFirst = true
        firstNs = ns
        say(["event": "first", "host_ns": ns])
    }
    lastNs = ns
    for v in out { let a = abs(v); if a > windowPeak { windowPeak = a } }
    if let fh = fhOpt { out.withUnsafeBufferPointer { fh.write(Data(buffer: $0)) } }
    frames += n
    if frames - lastLevel >= Int(rate) {
        say(["event": "level", "peak": Double(windowPeak), "frames": frames])
        peak = max(peak, windowPeak); windowPeak = 0; lastLevel = frames
    }
}
if err != noErr { fail("could not create the IO proc (\(err))", 4) }

func finish() {
    if let pid = procID {
        AudioDeviceStop(aggID, pid)
        AudioDeviceDestroyIOProcID(aggID, pid)
    }
    AudioHardwareDestroyAggregateDevice(aggID)
    AudioHardwareDestroyProcessTap(tapID)
    q.sync {
        peak = max(peak, windowPeak)
        if let fh = fhOpt {
            fh.seek(toFileOffset: 0)
            fh.write(header(frames: frames))
            fh.closeFile()
        }
    }
    // The rate measured against the clock, first buffer to last: if it
    // disagrees with `rate`, the file's length is wrong and mau5learn
    // refuses it rather than build a show on a stretched grid.
    let lastN = Double(frames)
    let span = Double(lastNs &- firstNs) / 1e9
    var d: [String: Any] = ["event": "done", "frames": frames, "peak": Double(peak),
                            "rate": rate, "tap_rate": tapRate,
                            "first_ns": firstNs, "last_ns": lastNs]
    if span > 2 { d["measured_rate"] = lastN / span }
    say(d)
    exit(0)
}

for s in [SIGINT, SIGTERM] {
    signal(s, SIG_IGN)
    let src = DispatchSource.makeSignalSource(signal: s, queue: .main)
    src.setEventHandler { finish() }
    src.resume()
    // keep the source alive
    objc_setAssociatedObject(tapDesc, "sig\(s)", src, .OBJC_ASSOCIATION_RETAIN)
}

err = AudioDeviceStart(aggID, procID)
if err != noErr { fail("could not start the tap (\(err))", 4) }
say(["event": "started", "rate": rate, "tap_rate": tapRate, "channels": channels, "pids": pids])
if let s = seconds {
    DispatchQueue.main.asyncAfter(deadline: .now() + s) { finish() }
}
dispatchMain()
