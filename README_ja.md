## MEA計測データ解析ライブラリ (PyMEA)

MEA計測データをPython3で読み込んで数値計算やグラフ描画を行うためのライブラリ。複雑な処理を抽象化してよりシンプルなコードでデータ解析を行うことができます。

## 目次
*   [環境構築](#環境構築)
*   [クラスの関係](#クラスの関係)
*   [import文](#import文)
*   [MEA計測データの読み込み](#mea計測データの読み込み)
    *   [フィルターなし (データをそのまま読み込む)](#フィルターなし-データをそのまま読み込む)
    *   [フィルターあり](#フィルターあり)
    *   [データの分割](#データの分割)
    *   [時刻データの先頭を0始まりにする](#時刻データの先頭を0始まりにする)
    *   [電位データのダウンサンプリング](#電位データのダウンサンプリング)
    *   [データの保存・再読み込み (.npz)](#データの保存再読み込み-npz)
*   [ピーク抽出](#ピーク抽出)
*   [グラフ描画](#グラフ描画)
    *   [64電極波形描画](#64電極波形描画)
    *   [1電極波形描画](#1電極波形描画)
    *   [ピークをプロット](#ピークをプロット)
    *   [拍動周期ごとの波形を重ね合わせて描画](#拍動周期ごとの波形を重ね合わせて描画)
    *   [波形を縦に積み上げて描画](#波形を縦に積み上げて描画)
    *   [ラスタープロット](#ラスタープロット)
    *   [ヒストグラム](#ヒストグラム)
    *   [2Dカラーマップ描画](#2dカラーマップ描画)
    *   [3Dカラーマップ描画](#3dカラーマップ描画)
    *   [ライン状心筋細胞ネットワークのカラーマップ描画](#ライン状心筋細胞ネットワークのカラーマップ描画)
*   [動画作成](#動画作成)
*   [数値計算](#数値計算)
    *   [ISI (拍動間隔) の計算](#isi-拍動間隔-の計算)
    *   [FPD (細胞外電位継続時間) の計算](#fpd-細胞外電位継続時間-の計算)
    *   [伝導速度の計算](#伝導速度の計算)
    *   [電極間距離の計算 (直線距離を計算)](#電極間距離の計算-直線距離を計算)
    *   [速度ベクトルから伝導速度を計算](#速度ベクトルから伝導速度を計算)
*   [Article](#article)
*   [Claude Code スキル](#claude-code-スキル)
*   [Language](#language)

---


## 環境構築

1. [Gitのインストール](https://qiita.com/takeru-hirai/items/4fbe6593d42f9a844b1c)
2. [Python3のインストール](https://www.python.org/downloads/release/python-31211/) (3.12.11 推奨 ※devcontainerと同一バージョン)
3. PyMEAのインストール
以下のコマンドをGit bash上で実行する (必要なライブラリは自動でインストールされる)

```bash
pip install git+https://github.com/kkito0726/MEA_modules.git
```

アップデートする場合は以下のコマンドを実行する

```bash
pip install -U git+https://github.com/kkito0726/MEA_modules.git
```

pip は `setup.py` のバージョンで更新の要否を判断するため、バージョンが変わっていない場合は更新されない。バージョンに関係なく最新版を入れ直す場合は以下を実行する (`--no-deps` は依存パッケージの再インストールを省くオプション)

```bash
pip install -U --force-reinstall --no-deps git+https://github.com/kkito0726/MEA_modules.git
```

---

## クラスの関係

このライブラリはPyMEAクラスのインスタンスを作成してグラフ描画や数値計算を行う。業務領域事にクラスを分割してそれぞれのインスタンスをPyMEAクラスが保持する。

```bash
PyMEA
   ├── data:       MEA        # 計測データを保持するクラス (電位データ, GAIN, サンプリングレート)
   ├── fig:        FigMEA     # グラフ描画の責務
   ├── calculator: Calculator # 数値計算の責務 (ISI, FPD, Conduction Velocity, etc)
   ├── electrode:  Electrode  # 電極の位置情報を保持するクラス
```

---

## import文

```python
from pyMEA import *
```

デフォルトimportでは[pyMEA/__init__.py](https://github.com/kkito0726/MEA_modules/blob/main/pyMEA/__init__.py)のオブジェクト (クラス, 関数など)がすべて読み込まれる。これ以外のオブジェクトをimportしたい場合はリポジトリを確認してimport文を記述する。

---

## MEA計測データの読み込み

```python
def read_MEA(
    hed_path: str,               # .hedファイルのパス
    start: int,                  # 読み込み開始時間 (s)
    end: int,                    # 読み込み終了時間 (s)
    electrode_distance: int,     # 電極間距離 (μm)
    filter_type=FilterType.NONE, # フィルタータイプデフォルトでフィルターなし
) -> PyMEA
```

### フィルターなし (データをそのまま読み込む)

```python
# サンプルコード
from pyMEA import *

hed_path = "/User/you/your_record_data.hed"
start, end = 0, 30
electrode_distance = 450

mea = read_MEA(hed_path, start, end, electrode_distance)
```

> 📖 **`.hed` / `.bio` がどう読み込まれるのか**（ヘッダーの解読 → ビット列の読み出し →
> 電位への換算 → GAIN 補正 → 時刻軸の合成）を1手順ずつ解説した
> [`.hed` / `.bio` 読み込みのしくみ](./docs/api/hed_bio_io.md) を用意しています。
> 電位の単位・測定範囲・時刻の起点といった、解析結果の解釈に直結する内容を含むので、
> 初めて使う際は一読を推奨します。

### フィルターあり
```python
# 移動平均で処理する (神経細胞の計測データでよく使われる)
mea = read_MEA(hed_path, start, end, electrode_distance, FilterType.FILTER_MEA)

# 心筋細胞の平均波形を算出する
# 平均波形を計算する範囲を変えたい場合は引数front, backを変更する
mea = read_MEA(hed_path, start, end, electrode_distance, FilterType.CARDIO_AVE_WAVE)
```

### ノイズ除去 (S/N比改善)

弱い信号のS/N比を上げたい場合のデノイズプリセット。`CARDIO_AVE_WAVE` と違い**全時系列を保持**する (ISI・拍動間変動などが残る)。

```python
# 心筋 (強〜中信号): ドリフト除去 + 共通モードノイズ除去
mea = read_MEA(hed_path, start, end, electrode_distance, FilterType.CARDIO_DENOISE)

# 微弱な心筋: 帯域通過 + 共通モードノイズ除去
mea = read_MEA(hed_path, start, end, electrode_distance, FilterType.CARDIO_DENOISE_WEAK)

# 神経: スパイク帯(100-3000Hz)のみ通過
mea = read_MEA(hed_path, start, end, electrode_distance, FilterType.NEURO_DENOISE)
```

プリセットを使わず、デノイズメソッドを直接合成して独自パイプラインを組むこともできる (いずれもゼロ位相でピークタイミングを変えず、新インスタンスを返す)。`mea` のメソッドとして呼べば、デノイズ後のデータで再構築した `PyMEA` が返るので `fig` / `calculator` もそのまま使える。

```python
# ハイパス(ドリフト除去) / バンドパス / 共通中央値リファレンス / ウェーブレット縮退
denoised = mea.highpass(cutoff=1).common_median_reference()  # PyMEA を返す
denoised = mea.bandpass(low=100, high=3000)
denoised = mea.wavelet_denoise(wavelet="db4")

# fig・calculator はデノイズ後データに追従済み (組み直し不要)
peak_index = detect_peak_neg(denoised.data)
snr = denoised.calculator.snr(peak_index, ch=6)   # スパイク振幅 / 静穏区間ノイズRMS
denoised.fig.showAll()
```

`mea.data.xxx()` (MEA を直接触る) 場合だけは `fig` / `calculator` が追従しないので、`Calculator` / `FigMEA` を手で組み直す必要がある。

> **手法選定の目安**: 心筋(強)は `CARDIO_DENOISE`、微弱な心筋は `CARDIO_DENOISE_WEAK`、神経は `NEURO_DENOISE`。`wavelet_denoise` は強信号で最もS/Nが上がるが、微弱信号では弱スパイクを削るおそれがあるため `snr` で検出を確認すること。

詳しい使い方・手法の選び方・注意点は [ノイズ除去 (S/N比改善) の使い方](docs/api/denoising.md) を参照。

### データの分割
```python
# 読み込んだデータを任意の期間切り出す
# read_MEAでは読み込み期間を整数でしか指定できないがここでは小数も可能
mea_slice = mea.from_slice(0.25, 0.5)

# 拍動周期ごとにデータを切り出す
# 例: ch 5を基準電極とする
peak_index_neg = detect_peak_neg(mea.data)
mea_list = mea.from_beat_cycles(peak_index_neg, base_ch=5)
```

### 時刻データの先頭を0始まりにする
```python
# 途中から読み込んだデータでグラフ描画するときに時刻データを0始まりにしたい時
mea = mea.init_time()
```

### 電位データのダウンサンプリング
```python
# 1/10にダウンサンプリングする
down_sampled_mea = mea.down_sampling(10)
```

### データの保存・再読み込み (.npz)
MEA計測データは容量が大きいため、解析の中間結果を圧縮した `.npz` で保存して再利用できる。
電位データは内部的に float32 で保持しているため、`.hed`/`.bio` から読み直すより高速・軽量に扱える。

```python
# 保存 (dtypeで容量と精度を選択)
mea.save_npz("data.npz")                     # int16 (既定。最小サイズ)
mea.save_npz("data.npz", dtype="float32")    # float32 (ビット完全一致)

# 再読み込み (サンプリングレート・GAIN・時刻・電極間距離はメタ情報から復元)
mea = read_MEA_npz("data.npz")   # 電極間距離も保存済みのため引数不要
```

元の計測ファイル(`.hed`/`.bio`)と比べて、既定の int16 で **約 1/2** のサイズになる(縮む割合はデータ内容により変動)。

| dtype | 精度 | 目安サイズ | 用途 |
|---|---|---|---|
| `"int16"` (既定) | 16bit量子化 (誤差 < 半ADC-LSB＝測定分解能以下) | 最小 | 通常はこちら |
| `"float32"` | ビット完全一致 (無損失) | 小 | 厳密に元の値を保持したいとき |

> 注: int16 の誤差は測定器の分解能(1 LSB)の半分未満(信号振幅に対し約1/65000、典型値で0.0N μV程度)で、
> ピーク検出・ISI・FPD等の解析結果に影響しない。
> **振幅の実数値そのものが重要な研究テーマ(振幅の絶対値比較・微小変化の定量など)では `dtype="float32"` を使うこと。**

> **⚠️ 重要**: `.npz` は元データから派生した軽量コピー(int16は非可逆)。**計測生データ(`.hed`/`.bio`)は必ずバックアップとして保持し、削除しないこと。**

詳細(API・容量の目安・区間切り出しの活用・仕組み)は [.npz 保存・読み込みドキュメント](./docs/api/npz_io.md) を参照。

> 💡 **複数ファイルを一括変換したい場合**: Python不要の単一バイナリCLI **[mea2npz](./tools/mea2npz/README.md)** を使うと、フォルダ内の `.hed`/`.bio` をまとめて `.npz` に変換できます (pyMEA生成物と数値一致)。はじめての方は [かんたんマニュアル（初心者向け）](./docs/mea2npz_manual.md) を参照してください。
>
> ```bash
> # インストール（初回1回だけ。Go/Python不要）
> curl -fsSL https://raw.githubusercontent.com/kkito0726/MEA_modules/main/tools/mea2npz/install.sh | bash
>
> # フォルダ内の .hed をまとめて変換
> mea2npz ./measurements -recursive
> ```

> 注: 時刻行は保存せず、読込時に `start`/`SAMPLING_RATE`/データ長から `float64` で再生成する。
> このため `mea[0]` / `mea.times` は常に正確な時刻 (float64) を返す。

---
## ピーク抽出
- 下ピーク抽出, 上ピーク抽出, 上下ピーク抽出を行うメソッドをそれぞれ用意している
- デフォルトimportに対応している
```python
def detect_peak_neg(
    MEA_data: MEA,
    distance=3000, # ピークを取る間隔
    threshold=3,   # SD * thresholdより大きいピークを取る 
    min_amp=10,    # 最小のピークの閾値電位
) -> NegPeaks64:

def detect_peak_pos(
    MEA_data: MEA,
    distance=3000, # ピークを取る間隔
    threshold=3,   # SD * thresholdより大きいピークを取る 
    min_amp=10,    # 最小のピークの閾値電位
) -> PosPeaks64:

def detect_peak_all(
    MEA_data: MEA,
    threshold: tuple[int, int] = (3, 3), # SD * thresholdより大きいピークを取る (上, 下)
    distance=3000, # ピークを取る間隔
    min_amp=(10, 10), # 最小のピークの閾値電位 (上, 下)
    prominence=None,
    width=None,
) -> AllPeaks64:
```
```python
# サンプルコード
peak_index_neg = detect_peak_neg(mea.data)
peak_index_pos = detect_peak_pos(mea.data, threshold=2)
peak_index_all = detect_peak_all(mea.data, distance=5000, threshold=(2, 5))

# ch 5のピーク時刻 (s)を求める
time = mea.data[0][peak_index_neg[5]]
```
---
## グラフ描画

### 64電極波形描画

```python
def showAll(
        self,
        start=None,     # 描画開始時間 (s)
        end=5,          # 描画終了時間 (s)
        volt_min=-200,  # 最小電位 (μV)
        volt_max=200,   # 最大電位 (μV)
        figsize=(8, 8), # グラフの縦横比
        dpi=300,        # 解像度
        color: list[str] | list[list[float]] = None, # 波形の配色
        isBuf=False,    # グラフ画像のインスタンスを返すかどうか (Falseでグラフをjupyter上に表示)
    ) -> FigImage | None:
```
```python   
# サンプルコード
start, end = 0, 1
volt_min, volt_max = -300, 300
mea.fig.showAll(start, end, volt_min, volt_max)
```

### 1電極波形描画

```python
def showSingle(
    self,
    ch: int,
    start: int = None,
    end: int = None,
    volt_min=-200,
    volt_max=200,
    figsize=(8, 2),
    dpi=None,
    xlabel="Time (s)",
    ylabel="Voltage (μV)",
    color: str | None=None,
    isBuf=False,
) -> FigImage | None:
```
```python
# サンプルコード
mea.fig.showSingle(ch=2, start=0, end=1, volt_min=-300, volt_max=300)
```

### ピークをプロット

```python
def plotPeaks(
    self,
    ch: int,
    *peak_indexes: Peaks64,
    start: int = None,
    end: int = None,
    volt_min=-200,
    volt_max=200,
    figsize=(8, 2),
    dpi=None,
    xlabel="Time (s)",
    ylabel="Voltage (μV)",
    color: str | None=None,
    peak_color: list[str] | list[list[float]] = None,
    isBuf=False
) -> FigImage | None:
```
```python
# サンプルコード
# ピーク検出
peak_index = detect_peak_neg(mea.data)

# ピークをプロット
ch = 2
mea.fig.plotPeaks(ch, peak_index, start=0, end=1, volt_min=-300, volt_max=300)
```

### 拍動周期ごとの波形を重ね合わせて描画

各拍動の1stピークを基準に波形を切り出し、時刻を0始まりに揃えて重ね描きする。拍動ごとの波形のばらつきや、FPDの第2ピークの位置を一目で確認したいときに便利。

```python
# サンプルコード
import matplotlib.pyplot as plt

ch = 3                               # 重ね合わせる電極番号
before_sec = 0.05                    # 1stピークの何秒前から切り出すか
after_sec = 0.3                      # 1stピークの何秒後まで切り出すか

sr = mea.data.SAMPLING_RATE          # サンプリングレート (Hz)
peak_index_neg = detect_peak_neg(mea.data)

# 秒数をフレーム数に変換 (from_slice の引数は「フレーム番号」のため)
before_frame = int(before_sec * sr)
after_frame = int(after_sec * sr)

# 各1stピークの前後を切り出し、時刻を0始まりに揃える
mea_list = [
    mea.from_slice(
        index - before_frame,
        index + after_frame,
    ).init_time()
    for index in peak_index_neg[ch]
]

# 切り出した各波形を1枚に重ねて描画
plt.figure()
for m in mea_list:
    plt.plot(m.data[0], m.data[ch])
plt.ylim(-50, 150)
plt.xlabel("Time (s)")
plt.ylabel("Voltage (μV)")
plt.show()
```

> `mea.from_beat_cycles(peak_index_neg, base_ch=ch)` でも拍動周期ごとのMEAリストを取得できる (前後対称のマージン)。1stピークの前後を非対称に切り出したい場合は上記のように `from_slice` を使う。

### 波形を縦に積み上げて描画

```python
def showDetection(
    self,
    eles: list[int],
    start=None,
    end=None,
    adjust_wave=200,
    isDisplayCh = True, # 電極番号をY軸の目盛りに設定
    figsize=(12, 12),
    xlabel="Time (s)",
    ylabel="Electrode Number",
    dpi=300,
    color: list[str] | list[list[float]] = None,
    isBuf=False,
) -> FigImage | None:
```
```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
eles = [1, 2, 3, 4, 5] # 描画したい電極をリストに格納
mea.fig.showDetection(eles=eles, start=0, end=1)

# インデックス番号をY軸の目盛りにする (1, 2, 3....)
mea.fig.showDetection(eles=eles, start=0, end=1, isDisplayCh = False)
```

### ラスタープロット

```python
def raster_plot(
    self,
    peak_index: Peaks64,
    eles: list[int],
    tick_ch=1,
    figsize=(8, 8),
    start=None,
    end=None,
    dpi=300,
    isBuf=False,
) -> FigImage | None:
```
```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
eles = [1, 2, 3, 4, 5] # プロットしたい電極をリストに格納
mea.fig.raster_plot(peak_index=peak_index, eles=eles, start=0, end=1)
```
### ヒストグラム

```python
def mkHist(
    self,
    peak_index: Peaks64,
    eles: list[int],
    figsize=(20, 6),
    bin_duration=0.05,
    start=None,
    end=None,
    y_max=None,
    dpi=300,
    isBuf=False,
) -> FigImage | ndarray:
```
```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
eles = [1, 2, 3, 4, 5] # プロットしたい電極をリストに格納
mea.fig.mkHist(peak_index=peak_index, eles=eles, start=0, end=1)
```
### 2Dカラーマップ描画

```python
def draw_2d(
    self,
    peak_index: Peaks64,
    base_ch: int | None = None,
    mesh_num=100,  # mesh_num x mesh_numでデータを生成
    contour=False,  # 等高線で表示するかどうか
    isQuiver=True,  # 速度ベクトルを表示するかどうか
    dpi=300,
    cmap="jet",
    isBuf=False,
) -> VideoMEA | list[Gradient]:
```

```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
mea.fig.draw_2d(peak_index=peak_index)
```

### 3Dカラーマップ描画

```python
def draw_3d(
    self,
    peak_index: Peaks64,
    mesh_num=100,
    xlabel="X (μm)",
    ylabel="Y (μm)",
    clabel="Δt (ms)",
    dpi=300,
    isBuf=False,
) -> VideoMEA | Gradients:
```

```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
mea.fig.draw_3d(peak_index=peak_index)
```
### ライン状心筋細胞ネットワークのカラーマップ描画

```python
def draw_line_conduction(
    self,
    peak_index: Peaks64,
    amc_chs: list[int],
    base_ch: int | None = None,
    isLoop=True,
    dpi=300,
    isBuf=False,
) -> VideoMEA | None:
```
```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
amc_chs = [1, 2, 3, 4, 5, 6, 7, 8] # AMCの電極番号
mea.fig.draw_line_conduction(peak_index=peak_index, amc_chs=amc_chs)

# 環状の経路の場合
from pyMEA.presentation.plot.plot import circuit_eles

mea.fig.draw_line_conduction(peak_index=peak_index, amc_chs=circuit_eles, isLoop=True)
```

## 動画作成
グラフ描画のメソッドの引数にはisBufという引数があり、これをTrueにするとFigImageクラスのインスタンスが返る。このクラスはグラフ画像情報を保持するクラスであり、このインスタンスのリストをVideoMEAクラスに渡すことでGIF動画の再生や保存ができるようになる。カラーマップ描画系のメソッドは入力したデータのすべての拍動周期に対してグラフ描画するので、isBufをTrueにするとVideoMEAのインスタンスが返るようにしている。
```python
# フレーム間0.1秒で100フレーム分のGIF動画作成
# ここではshowAllメソッドを例に上げる
fig_images = [
    mea.fig.showAll(
        0 + i * 0.1, 
        1 + i * 0.1, 
        isBuf=True, 
        dpi=100, 
        figsize=(10, 8)
    ) 
    for i in range(100)
]
video = VideoMEA(fig_images)
video.save_gif("./output_64waves.gif", duration = 0.1) # 動画の保存
video.display_gif(duration = 0.1)                      # 動画をjupyter上で再生

# カラーマップのGIF動画作成
video = mea.fig.draw_2d(peak_index=peak_index, isBuf=True)
video.save_gif("./output_2d_color_maps.gif", duration = 0.1) # 動画の保存
video.display_gif(duration = 0.1)                      # 動画をjupyter上で再生
```

## 数値計算

### ISI (拍動間隔) の計算

```python
def isi(self, peak_index: Peaks64, ch) -> ISI:
```
```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
isi = mea.calculator.isi(peak_index, ch=2)
isi_mean = isi.mean # 算出されたISIの平均値
isi_std = isi.std # 算出されたISIの標準偏差
isi_se = isi.se # 算出されたISIの標準誤差
isi_stv = isi.stv # ISIのSTV (Short-Term Variability)を計算
isi_cv = isi.coefficient_of_variation # ISIのCV (変動係数, Coefficient of Variation)を計算
```

### FPD (細胞外電位継続時間) の計算

```python
def fpd(
    self,
    neg_peak_index: NegPeaks64,
    ch: int,
    peak_range=(30, 110), # 2ndピークの電位範囲
    stroke_time=0.02,     # 1stピークのストロークの期間 (s)
    fpd_range=(0.1, 0.4), # FPDとして採用する範囲
    prominence=None, # find_peaksのパラメータ
    width=None, # find_peaksのパラメータ
) -> FPD:
```
```python
# サンプルコード
# ch 2のFPD (s)を算出する
peak_index = detect_peak_neg(mea.data)
fpd = mea.calculator.fpd(peak_index, ch=2)
fpd_mean = fpd.mean # 算出されたFPDの平均値
fpd_std = fpd.std # 算出されたFPDの標準偏差
fpd_se = fpd.se # 算出されたFPDの標準誤差
fpd_stv = fpd.stv # FPDのSTV (Short-Term Variability)を計算
fpd_cv = fpd.coefficient_of_variation # FPDのCV (変動係数, Coefficient of Variation)を計算

# FPD算出のために抽出したピークの位置を確認する
fpd.show()
```

### 伝導速度の計算

```python
def conduction_velocity(self, peak_index: Peaks64, ch1: int, ch2: int) -> ConductionVelocity:
```

```python
# サンプルコード
# ch 9とch 54間の伝導速度 (m/s)を算出する
peak_index = detect_peak_neg(mea.data)
conduction_velocity = mea.calculator.conduction_velocity(peak_index, ch1=9, ch2=54)
mean = conduction_velocity.mean # 算出された伝導速度の平均値
std = conduction_velocity.std # 算出された伝導速度の標準偏差
se = conduction_velocity.se # 算出された伝導速度の標準誤差
stv = conduction_velocity.stv # 伝導速度のSTV (Short-Term Variability)を計算
cv = conduction_velocity.coefficient_of_variation # 伝導速度のCV (変動係数, Coefficient of Variation)を計算
```

### 電極間距離の計算 (直線距離を計算)

```python
def distance(self, ch1: int, ch2: int) -> np.float64:
```

```python
# サンプルコード
# ch 9とch 54の直線距離を算出する
distance = mea.calculator.distance(ch1=9, ch2=54)
```

### 速度ベクトルから伝導速度を計算

```python
def gradient_velocity(self, peak_index: Peaks64, base_ch=None, mesh_num=8):
```

```python
# サンプルコード
peak_index = detect_peak_neg(mea.data)
gradient_velocity = mea.calculator.gradient_velocity(peak_index)
```

## Claude Code スキル

[Claude Code](https://docs.anthropic.com/en/docs/claude-code)を使用している場合、pyMEA専用のコード生成スキルを利用できます。自然言語で解析内容を指示するだけで、pyMEAを使った解析コードを自動生成します。

### インストール（推奨: リポジトリルートで使用）

本リポジトリをクローンし、リポジトリルートでClaude Codeを起動してください。プロジェクトスキルとして自動的に利用可能になります。

```bash
git clone https://github.com/kkito0726/MEA_modules.git
cd MEA_modules
```

**リポジトリルートでの使用を推奨する理由**: スキルがpyMEAのソースコードを直接参照できるため、より正確なコード生成が可能です。メソッドのシグネチャや型情報、内部実装を確認しながら回答するため、グローバルインストールより高品質な結果が得られます。

### グローバルインストール（非推奨）

どのプロジェクトからでも使えるようにグローバルインストールすることも可能ですが、ソースコードを参照できないため回答の精度が下がります。

```bash
# リポジトリをクローン後に実行
mkdir -p ~/.claude/skills/pyMEA-codegen
cp -r MEA_modules/.claude/skills/pyMEA-codegen/ ~/.claude/skills/pyMEA-codegen/
```

### 更新

```bash
cd MEA_modules
git pull
# グローバルインストールしている場合のみ
cp -r .claude/skills/pyMEA-codegen/ ~/.claude/skills/pyMEA-codegen/
```

### 使い方

Claude Codeのプロンプトで `/pyMEA-codegen` に続けて解析内容を指示します。

```
/pyMEA-codegen データを読み込んでch6のISIを計算してグラフ表示してください
```

---

## Article
[K.Kito *et al* (2024) *Biophysics and Physicobiology*, e210026](https://doi.org/10.2142/biophysico.bppb-v21.0026)

## Language
[English](./README.md)