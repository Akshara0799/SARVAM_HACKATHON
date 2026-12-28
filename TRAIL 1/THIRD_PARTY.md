# Third-party models and code

| Used for | Project | Licence |
|---|---|---|
| Lip sync | [MuseTalk 1.5](https://github.com/TMElyralab/MuseTalk) | MIT for code and weights |
| Image encoder | [sd-vae-ft-mse](https://huggingface.co/stabilityai/sd-vae-ft-mse) | MIT |
| Speech features | [whisper-tiny](https://huggingface.co/openai/whisper-tiny) | Apache 2.0 |
| Face tracking | [MediaPipe Face Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker) | Apache 2.0 |

Weights are downloaded when the app first runs. They are not in this repository.

**Before selling this:** MuseTalk's README says its weights were trained partly on the HDTF
dataset, and asks companies to confirm commercial use with the owners of HDTF.

`lipdub/lipsync.py` follows the inference code of MuseTalk, which carries this notice:

> MIT License
>
> Copyright (c) 2024 Tencent Music Entertainment Group
>
> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
> associated documentation files (the "Software"), to deal in the Software without restriction,
> including without limitation the rights to use, copy, modify, merge, publish, distribute,
> sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or
> substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
> NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
> NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
> DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT
> OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
