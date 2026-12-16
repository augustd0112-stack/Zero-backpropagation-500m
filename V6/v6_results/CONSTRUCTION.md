# Source-only reconstruction on Windows x64

Command `py -3.12 -B v6_verify_construction.py`

~~~text
Python 3.12.10, NumPy 2.5.1, zlib 1.3.1
Verified 57 compiler sources against the V6 freeze.
Constructing v6-small ...
v6-small SHA-256 a17d01cbf815a7f65f301472be11a4a2283c457975a609dd00400fc096970b82
PASS v6-small  33,808,101 parameters
Constructing v6-500m ...
v6-500m SHA-256 f8b395b3924a4fb93022f1b05b272abb8cad84bfab00c1838117150829479e61
PASS v6-500m  500,000,000 parameters
~~~

