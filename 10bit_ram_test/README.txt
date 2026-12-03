Experimental Sony ILCE-7M3 4.04 RAM table test. Not a validated 10-bit recording mode.
Extract into windows/10bit_ram_test. Disconnect camera, run build.cmd and inspect both dry runs. Do not run apply until the build logs have been reviewed.
Only six bytes at 0x63e34461 are changed, guarded by identity, stock OpenGate blocks and full table SHA-256. Separate restore module. No input depth change. USB loader temporarily writes a helper file to service storage. Power-cycle recovery not guaranteed. Cache visibility and active record selection not verified.
