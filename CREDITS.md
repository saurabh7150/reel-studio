# Credits

The studio's own code was written from scratch. The parts below were made by others.

## Included in this repository

| Part | From | Licence |
|---|---|---|
| `fx/models/modnet.onnx`, cuts a person out of the background | [MODNet](https://github.com/ZHKKKe/MODNet) | Apache-2.0 |
| `fx/models/yunet.onnx`, finds faces | [YuNet](https://huggingface.co/opencv/face_detection_yunet) from the OpenCV Zoo | MIT |
| `fx/models/text.onnx`, finds text in a picture | [PP-OCRv3 text detection](https://huggingface.co/PaddlePaddle/PP-OCRv3_mobile_det) by PaddlePaddle | Apache-2.0 |
| `fx/web/land.js`, outlines of the continents | [Natural Earth](https://www.naturalearthdata.com) | public domain |
| `sound/bank.flac`, recorded sounds and instruments | see below | CC0 |

## Installed by setup, not included

- [three.js](https://threejs.org) (MIT) and [Playwright](https://playwright.dev) (Apache-2.0)
- Fonts from [Fontsource](https://fontsource.org), with open licences (SIL OFL 1.1 or Apache-2.0)
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT) with the speech model Whisper large-v3-turbo by OpenAI (MIT)
- [OpenCV](https://opencv.org), [ONNX Runtime](https://onnxruntime.ai), NumPy, SciPy and Pillow
- [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api) (MIT) and the [Anthropic SDK](https://github.com/anthropics/anthropic-sdk-python) (MIT)
- [Shapely](https://shapely.readthedocs.io) (BSD-3-Clause)
- [Blender](https://www.blender.org) (GPL), only when you ask for it with `setup --film`; films made with it are yours
- [ffmpeg](https://ffmpeg.org), [Node.js](https://nodejs.org) and Google Chrome, which you install yourself

## Sounds

The sound effects and drums are recordings from [FSD50K](https://zenodo.org/records/4060432), a collection of sounds from [Freesound](https://freesound.org). Its sounds have different licences. Only sounds under [CC0](https://creativecommons.org/publicdomain/zero/1.0/) were used here, 65 in all. CC0 asks for no credit. We name the people because they earned it. The numbers are Freesound sound numbers.

| Person on Freesound | Sounds |
|---|---|
| Adam_N | 148995, 148997 |
| aerror | 328768 |
| AudioPapkin | 430977 |
| bbrocer | 382654 |
| benjaminharveydesign | 316642 |
| chaosportal | 137105 |
| Clurky | 426256 |
| cmorris035 | 319154 |
| eardeer | 400997 |
| Kreastricon62 | 353241 |
| Kubuzz | 334941 |
| Kyanite_ | 432910 |
| kyles | 406173, 406197 |
| lematt | 81754 |
| Loremonger | 395824 |
| Matias.Reccius | 45057, 45063 |
| menegass | 99841, 99856 |
| mmiron | 130404, 130407, 130411, 130416, 130418, 130421, 130426 |
| nabz871 | 191600 |
| newagesoup | 369117 |
| NHumphrey | 204466 |
| nickyg11p | 390877 |
| qubodup | 182571 |
| Reitanna | 332668 |
| rui_aires | 417548 |
| s-cheremisinov | 402194, 402196, 402204, 402209, 402262 |
| SamuelGremaud | 411841 |
| Samulis | 373364, 373365, 373367, 373368 |
| shnur_ | 400115 |
| Sillyslimeball | 333575 |
| soneproject | 422316, 422325 |
| spy15 | 270871 |
| ssierra1202 | 391951 |
| stamperadam | 96082, 96085, 96094, 96097, 96106, 96109 |
| StarTowerStudio | 424988 |
| stomachache | 29776, 169619 |
| swordofkings128 | 397609 |
| totalcult | 388543, 388544 |
| TylerAM | 389665 |
| zinzan_101 | 91793 |

The piano, zither and lute notes come from the [Versilian Community Sample Library](https://github.com/sgossner/VCSL), also CC0. The marimba and bell notes are from the Freesound list above.

Six sounds (key, riser, ding, glitch, tick, notify) are made by code in `sound/sfx.py`. The music beds are put together by `sound/music.py` from these recordings and a bass made by code. `sound/build_bank.py` shows how each recording was cut.

FSD50K: E. Fonseca, X. Favory, J. Pons, F. Font, X. Serra. "FSD50K: an open dataset of human-labeled sound events." IEEE/ACM Transactions on Audio, Speech, and Language Processing, vol. 30, 2022.

The short English recording in `tests/speech.mp3` is Freesound 405262 by mousepatrol (CC0), taken from FSD50K.
