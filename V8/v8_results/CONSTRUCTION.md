# Source-only reconstruction on Windows x64

Command `py -3.12 -B v8_verify_construction.py`

~~~text
Python 3.12.10, NumPy 2.5.1, zlib 1.3.1
Verified 69 compiler sources against the V8 freeze.
Constructing v8-small ...
v8-small SHA-256 1d7672b6cd73e4a3987bdd3a5f7fedf1e4da0eb57e4626ae541a41b4de05d8c5
PASS v8-small  49,293,669 parameters
Constructing v8-500m ...
v8-500m SHA-256 f3481c345368b1ba70f478ab11e995cc5216b34e3ebff97c121c9e3bae9cedf9
PASS v8-500m  500,000,000 parameters
~~~

