Experimental dual table patch, Sony A7 III 4.04. BUILD ONLY until reviewed.
AVC 0x63e3458d: 64 29 01 00 05 07 -> 7a 2a 02 01 04 06.
Imola 0x63e38bfc: 00 01 01 03 05 07 -> 01 02 01 03 04 06.
Checks both full table hashes and exact captured object/reserves before applying. Dynamic object relocation causes refusal. Restore only recognizes stock or exact dual-patch tables.
Not atomic across processors; rollback best effort. Does not change ISP source precision, does not prove memory sizing model. Never run while recording. Temporary service library writes still occur.
