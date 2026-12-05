![ObjectSound — a loudspeaker, a measured receiver, and the corresponding object response](docs/media/cover.jpg)

- 3D Explorer: [Open the online preview](https://in03x.github.io/objectsound-demo/)
- Hugging Face: [ObjectSound dataset](https://huggingface.co/datasets/IN03X/ObjectSound)

**ObjectSound is a measured acoustic dataset of how objects change the sound reaching a microphone.** Each response compares the received magnitude with and without the object at matched loudspeaker and microphone directions.

**7 objects · 10 configurations · 100 Hz–20 kHz**

## Measurement Setup

![ObjectSound measurement apparatus in the anechoic chamber](docs/media/measurement-setup.jpg)

## Visualization

- 3D Explorer: [Open the online preview](https://in03x.github.io/objectsound-demo/)

[![Select a loudspeaker and receiver direction, inspect the response, and compare original and filtered audio](docs/media/explorer.gif)](https://in03x.github.io/objectsound-demo/)

- Local setup: [Run the explorer locally](docs/visualization.md)

## Download

### Set Up the Environment

Install [Git](https://git-scm.com/install/windows) and [Miniconda](https://www.anaconda.com/docs/getting-started/miniconda/install/windows-gui-install). On Windows, run these commands in Anaconda Prompt.

```console
git clone https://github.com/IN03X/ObjectSound.git
cd ObjectSound
conda create -n objectsound python=3.11 pip -y
conda activate objectsound
python -m pip install -r requirements.txt
```

### Get the Data

- `responses_2048/` contains 88,258 processed responses at **2,048 frequency points**.
- `responses_256/` contains **256-band** versions of the same measurements for the 76,835 direction pairs eligible for the benchmark.

- Data download: [ObjectSound review release](https://github.com/IN03X/ObjectSound/releases/tag/review-v1)

Extract both ZIP files into `dataset/`. To use [GitHub CLI](https://cli.github.com/), sign in with `gh auth login` and run the following commands.

```console
gh release download review-v1 --repo IN03X/ObjectSound --pattern "objectsound-responses-*.zip" --pattern "LICENSE-DATA.md" --dir dataset
python -m zipfile -e dataset/objectsound-responses-2048.zip dataset
python -m zipfile -e dataset/objectsound-responses-256.zip dataset
```

- Data layout: [File formats and fields](docs/data.md)
- Measurement coverage: [Sampling grids by configuration](docs/coverage.md)

<details>
<summary>Repository and data layout</summary>

```text
objectsound.py         Entry point for reading, training, and visualization
dataset/               Downloaded measurements
├── responses_2048/      Full measurements at 2,048 points
└── responses_256/       Benchmark subset at 256 bands
train/
├── baseline.py          ExtraTrees-PCA training and evaluation
└── benchmark-splits.npz Saved split indices and baseline settings
reader/                 Response-loading code
docs/                  Data formats, figures, and benchmark results
viewer/                Interactive 3D explorer
requirements.txt       Python dependencies
```

Run `python objectsound.py --help` to list the commands.

</details>

## Read One Response

Start a Python session with `python`. Enter each direction as `(elevation, azimuth)` in degrees. The function returns the 256 band centers in Hz and the response in dB.

```python
from objectsound import read_response
hz, db = read_response("paperbox_0.5m_1152", incident=(35, 0), receiver=(30, 330))
```

Pass `resolution=2048` to read the full spectrum.

## Train

Training and evaluation use the 256-band responses in `responses_256/`. This example fits ExtraTrees-PCA on one saved split.

```python
from objectsound import train_baseline
scores = train_baseline("paperbox_0.5m_1152", task="sparse20", fold=0)
```

- Benchmarks: [Results and training options](docs/benchmarks.md)
- ExtraTrees-PCA: [RMSE by configuration](docs/benchmarks.md#extratrees-pca-by-configuration) · [MAE and split variability](docs/benchmarks.md#extratrees-pca-mae-by-configuration)
- All 16 baselines: [Per-configuration comparison](docs/benchmark-details.md)

## Citation

Runbang Wang, Zhibin Lin, and Qiuqiang Kong. *ObjectSound: A Dataset of Measured Magnitude Responses Across Incident and Receiver Directions.*

## License

The code is available under the [MIT License](LICENSE). The measurement data are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

- Audio and fonts: [Explorer credits](https://in03x.github.io/objectsound-demo/credits.html)
