# Third-party notices and embedded-artifact filter

## Rights boundary

The owner confirms ownership of the artwork originals and reproduction rights. The original artwork and its derived raster studies remain under the restricted-materials license. Neither their pixels nor their source-specific analytical records are granted under MIT. Retain the original bytes and all existing rights notices.

## Identified embedded color profiles

- Preserved JPEG and extracted ICC: 456-byte sRGB profile with the copyright tag "Google Inc. 2016"; SHA-256 12afb4d9953adee0607d347daee5b78b18d6b3cab2d572b88970703f5edb37bc.
- All 24 PNGs examined: four have no embedded ICC profile; twenty contain the same compressed iCCP payload. Decompression of the shared payload yields exactly the above 456-byte profile SHA-256. Four without an ICC: ATLAS.png, REGIONS.png, raster-atlas/dark-value-mask.png, raster-atlas/nonwhite-proxy.png.
- Research profile: 588-byte Little CMS built-in sRGB profile; embedded statement "No copyright, use freely"; SHA-256 4c989a9f87f925a5637ad4a046fab193608ac61b1975d94ddcb1115a7048d299. [Little CMS upstream license](https://github.com/mm2/Little-CMS/blob/master/LICENSE) is MIT. Retain the original embedded notice.
- Nested workflow archive: three members previously decompressed and verified byte-identical to the repository specifications and manifest. The procedure members receive the same license as their standalone equivalents; the archive does not contain a separate fingerprint.

## Google profile provenance and disposition

The upstream [Skia ICC writer](https://skia.googlesource.com/skia/+/f9ad2cd4cc19f5066b76bc7baaf245e1c5caa0fb/src/encode/SkICC.cpp) explicitly writes the exact copyright tag above. Its source uses a BSD-style license, and the LICENSE at that same commit was retrieved. This is strong provenance evidence, not a byte-identical match to a separately published upstream binary or a verified version of the generating software. Retain the embedded copyright and reproduce the upstream notice below as a conservative compliance measure. Do not claim ownership of, or MIT-relicense, the Google profile. No destructive stripping, conversion or alteration of preserved originals is authorized. The exact profile provenance/license applicability remains a narrow unresolved issue if separate redistributable profile authority is required.

## Dependency

Pillow 12.3.0 is referenced in requirements files, not vendored as a library in the reviewed tree. Its tagged LICENSE identifies MIT-CMU. The dependency remains governed by its own terms; installed or redistributed binary distributions may have additional component notices. See https://github.com/python-pillow/Pillow/blob/12.3.0/LICENSE.

## Skia upstream license (retrieved at f9ad2cd4cc19f5066b76bc7baaf245e1c5caa0fb)

```text
Copyright (c) 2011 Google Inc. All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are
met:

  * Redistributions of source code must retain the above copyright
    notice, this list of conditions and the following disclaimer.

  * Redistributions in binary form must reproduce the above copyright
    notice, this list of conditions and the following disclaimer in
    the documentation and/or other materials provided with the
    distribution.

  * Neither the name of the copyright holder nor the names of its
    contributors may be used to endorse or promote products derived
    from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
"AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
(INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
```

## Pillow 12.3.0 upstream license

```text
The Python Imaging Library (PIL) is

    Copyright © 1997-2011 by Secret Labs AB
    Copyright © 1995-2011 by Fredrik Lundh and contributors

Pillow is the friendly PIL fork. It is

    Copyright © 2010 by Jeffrey 'Alex' Clark and contributors

Like PIL, Pillow is licensed under the open source MIT-CMU License:

By obtaining, using, and/or copying this software and/or its associated
documentation, you agree that you have read, understood, and will comply
with the following terms and conditions:

Permission to use, copy, modify and distribute this software and its
documentation for any purpose and without fee is hereby granted,
provided that the above copyright notice appears in all copies, and that
both that copyright notice and this permission notice appear in supporting
documentation, and that the name of Secret Labs AB or the author not be
used in advertising or publicity pertaining to distribution of the software
without specific, written prior permission.

SECRET LABS AB AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS
SOFTWARE, INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS.
IN NO EVENT SHALL SECRET LABS AB OR THE AUTHOR BE LIABLE FOR ANY SPECIAL,
INDIRECT OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM
LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE
OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR
PERFORMANCE OF THIS SOFTWARE.
```

The upstream notices are reproduced as notices, not as an assertion that the repository contains the Skia or Pillow source code. No third-party ownership of the artwork is inferred.
