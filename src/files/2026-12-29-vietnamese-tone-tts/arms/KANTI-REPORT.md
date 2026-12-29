# Kanti Tiny CPU smoke test

Concourse build `vietnamese-tone-tts/kanti/2` completed on cpu-worker-2. This is a smoke test, not a tone-accuracy result.

36 stimulus samples completed; median RTF 0.0610; maximum process peak RSS 29855744 bytes. Setup excluded from RTF. HEAD preflight sum: 949862 bytes. No scoring performed.

Full raw archive: `s3://blades68-3d/vietnamese-tone-tts/kanti-b2-7418232.tar.gz`; SHA-256 `67d38c4f3769ca999639ea9753a4c8636072f284c1adbb54f0d677cf461a93e1`. The pipeline verified S3 read-back against its pre-upload digest.

IPA probe: full `ŋɔːj˨˩` input **not supported**: tone letters lack mappings. The partial call `kt_ids([0,31,34,50,16,0], 6, 11, sink, out)` returned audio; this is not evidence of tone realization.

## Seed 11 clips

**ma**
<audio controls src="report-clips/kanti/00-11.wav"></audio>

**má**
<audio controls src="report-clips/kanti/01-11.wav"></audio>

**mà**
<audio controls src="report-clips/kanti/02-11.wav"></audio>

**mả**
<audio controls src="report-clips/kanti/03-11.wav"></audio>

**mã**
<audio controls src="report-clips/kanti/04-11.wav"></audio>

**mạ**
<audio controls src="report-clips/kanti/05-11.wav"></audio>

**ba**
<audio controls src="report-clips/kanti/06-11.wav"></audio>

**bá**
<audio controls src="report-clips/kanti/07-11.wav"></audio>

**bà**
<audio controls src="report-clips/kanti/08-11.wav"></audio>

**bả**
<audio controls src="report-clips/kanti/09-11.wav"></audio>

**bã**
<audio controls src="report-clips/kanti/10-11.wav"></audio>

**bạ**
<audio controls src="report-clips/kanti/11-11.wav"></audio>
