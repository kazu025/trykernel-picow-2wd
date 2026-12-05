# TryKernel Pico W 2WD

Raspberry Pi Pico W（RP2040）とTryKernelを使って、2輪駆動ロボットを制御する学習用プロジェクトです。
UARTコンソールから左右のモーターの回転方向とPWMデューティ比を指定できます。

TryKernelに追加してきた同期・通信・周期イベントなどの機能を、実際のハードウェア制御へ応用することを目的としています。Pico SDKは使用せず、RP2040のレジスタを直接操作しています。

## 元のプロジェクトと今回の構成

本プロジェクトは、[TryKernel RP2040 2WD](https://github.com/kazu025/trykernel-rp2040-2wd)のPico W向け派生版です。
UARTによるHeartbeat通信監視と、通信タイムアウト時のモータ停止制御を実装しました。

2026年12月6日には、車輪を浮かせた状態で通信断による左右モータの停止と、
通信復帰後に自動再始動しないことを実機確認しました。

Wi-Fi操作および床上走行時の停止距離評価は今後の課題です。

元の2WD版は、[TryKernel RP2040 Console](https://github.com/kazu025/trykernel-rp2040-console)を元にしています。
元のプロジェクトでは、RTOS機能の拡張に加え、温度センサー、MPU6050、電力モニター、LCD、SPI Flashなどを使った実験を行っていました。

2WD向けにUART・LED・モーターを中心とする構成へ整理し、その後VL53L1Xの距離測定とMPU系ジャイロの表示・補正を追加しました。
温度センサー、電力モニター、LCD、SPI Flashなどの旧ソースは参考用として残していますが、現在はビルド・起動対象から外しています。
距離センサーが未接続でもコンソールは起動しますが、測距できない間は前進を許可しません。後退・左右旋回は可能です。ジャイロは`gyro`コマンド実行時に初期化します。

TryKernelの原典は、CQ出版社『Interface』2023年7月号「ラズパイPicoで1500行 ゼロから作るOS」のシングルコア版Try Kernelです。

## RTOS機能とその応用

原典から引き継いだ機能と、これまでの拡張を含め、次の機能を備えています。

- 優先度に基づくタスク実行とPendSVによるコンテキスト切り替え
- タスク生成・起動・終了、遅延、起床待ち・起床
- セマフォ、イベントフラグによる同期
- ミューテックスと動的優先度継承
- 固定長メッセージキューによるタスク間通信
- タイムアウト付き待ち処理
- SysTickによる10ms刻みの時間管理
- 周期イベントの生成・開始・停止・削除・状態参照

現在の2WDアプリケーションでは、UART受信通知にイベントフラグ、UART送信の保護やLEDの周期通知にセマフォを使用しています。
周期イベントはLED制御（100ms周期）とモーターの加減速（50ms周期）に使用しています。各周期ハンドラはセマフォを通知し、ハードウェアの更新はタスク側で行います。

元のConsole版ファームウェアで測ったタスクの待ち時間超過と、2WDの停止距離への関係は[周期タスクの起床遅延と停止距離](docs/latency-and-stopping-distance-2026-10-13.md)に記録しています。

Heartbeat監視には50ms周期のイベントハンドラとセマフォを使用しています。周期ハンドラはセマフォを通知し、Heartbeat監視タスクが通信状態とタイムアウトを判定します。UART受信処理と監視処理を別タスクに分離することで、コマンド処理と周期的な通信監視を独立させています。

## 現在できること

- 左右モーターの独立した正転・逆転・停止
- 左右モーターを組み合わせた前進・後退・左右旋回
- 0〜100のPWMデューティ指定（PWM周波数は20kHz）
- UARTコマンドによる操作と通信状態の確認
- VL53L1Xによる距離測定と5点移動平均
- 測距値が200 mm以下になったときのモーター自動停止
- 周期イベントによる走行指令の段階的な加減速
- MPU系ジャイロのXYZ角速度表示と静止時のゼロ点補正
- 外付けLEDの点灯・消灯・点滅
- 起動時のモーター停止
- UART経由のHeartbeat受信（専用制御バイト 0x02）
- 50ms周期の通信監視と約500msのタイムアウト検出
- Heartbeat受信停止・再開に応じた通信状態の更新
- PythonによるHeartbeatの周期送信・停止・再開テスト
- Heartbeat未接続・タイムアウト時の走行指令拒否
- Heartbeatタイムアウト時のモータ制御状態リセット
- Heartbeat再開後の自動再始動防止
- `status` コマンドによる左右モータの現在値・目標値の表示

ホビー用5Vモーターでの単体確認後、車体のモーターに接続し、左右とも`forward`指定で車体が前進することを実機確認しました。未使用コマンドとビルド対象の整理後も動作確認済みです。

## 使用ハードウェア

| 部品 | 今回の構成 |
|---|---|
| マイコン | Raspberry Pi Pico W（RP2040） |
| 車体 | 秋月電子で購入した2WD Mini Smart Robot Mobile Platform Kit for education |
| モーター | 車体付属のDCギヤードモーター（定格3〜6V） |
| モータードライバ | AE-DRV8835-S |
| モーター電源 | 単3形充電池3本（実測約3.8V） |
| 電源平滑用 | VMとGNDの間に電解コンデンサーを接続 |
| 距離センサー | 秋月電子 AE-VL53L1X |
| ジャイロ基板 | MPU-6050表記の基板（実機のWHO_AM_Iは0x70、MPU-6500相当） |
| 書き込み・UART | Raspberry Pi Debug Probe |

PicoはUSBから給電し、モーターは別の電池から給電します。Pico、ドライバ、モーター電源のGNDは共通にします。

## 配線

### PicoとDRV8835

DRV8835のMODEを3.3Vへ接続し、PHASE/ENABLEモードで使用します。
A側を左モーター、B側を右モーターに割り当てています。

| DRV8835端子 | 接続先 | 用途 |
|---|---|---|
| VCC | Pico 3V3 OUT（物理36番） | ロジック電源 |
| MODE | Pico 3V3 OUT（物理36番） | PHASE/ENABLEモード |
| GND | Pico GNDと電池のマイナス | 共通GND |
| VM | モーター用電池のプラス | モーター電源 |
| AIN1 | GPIO8（物理11番） | 左の回転方向 |
| AIN2 | GPIO9（物理12番） | 左のPWM |
| BIN1 | GPIO10（物理14番） | 右の回転方向 |
| BIN2 | GPIO11（物理15番） | 右のPWM |
| AOUT1 / AOUT2 | 左モーターの2端子 | モーター出力 |
| BOUT1 / BOUT2 | 右モーターの2端子 | モーター出力 |

電解コンデンサーはVMとGNDの間に並列に接続します。プラスをVM、マイナスをGNDへ接続し、電源電圧を上回る耐圧のものを使用します。モーター電源をPicoの3V3端子へ接続しないでください。

`forward`の実際の回転方向は、モーターの取り付け方と出力端子への配線で決まります。左右それぞれで前進方向になるよう確認してください。

### I²Cセンサー

VL53L1Xとジャイロ基板は、GP4・GP5のI²C0を共有します。配線変更はUSBとモーター電源を切ってから行います。

| センサー端子 | Picoの接続先 |
|---|---|
| VCC / 電源入力 | 3V3 OUT（物理36番） |
| GND | 共通GND（物理38番など） |
| SDA | GP4（物理6番） |
| SCL | GP5（物理7番） |
| ジャイロのAD0 | GND |
| ジャイロのXDA・XCL・INT | 未接続 |

`i2cscan`ではVL53L1Xが`0x29`、ジャイロが`0x68`で検出されています。I²Cアドレスと識別レジスタWHO_AM_Iは別の値です。今回のジャイロはWHO_AM_Iが`0x70`で、[MPU-6500の識別値](https://invensense.tdk.com/wp-content/uploads/2015/02/MPU-6500-Register-Map2.pdf)と一致します。ドライバはMPU-6050（0x68）とMPU-6500（0x70）の識別値を受け付けます。

### 外付けLED

Pico WのオンボードLEDは無線チップに接続されています。この版では、GP15（物理20番）から330 Ω程度の抵抗を通してLEDのアノードへ、カソードをGNDへ接続します。UARTの `led on/off/blink` で操作できます。

### UART

| Pico | Debug Probeまたは3.3V USB-UART変換器 |
|---|---|
| GPIO0 / TX（物理1番） | RX |
| GPIO1 / RX（物理2番） | TX |
| GND（物理3番など） | GND |

通信設定は**115200bps、8N1、フロー制御なし**です。
コンソールはUART0を使用します。PicoのUSB端子をUSBシリアルコンソールとして使う構成ではありません。

## ビルドと書き込み

GNU Make、Arm GNU Toolchain（`arm-none-eabi-gcc`など）、RP2040対応のOpenOCDを用意してください。ホストテストにはCコンパイラ（`cc`）も必要です。

```bash
cd /home/kazu/Public/800-GitHubUp/063_TryKernel2WD_wifi
make
```

既存の作業ディレクトリで作り直す場合は、次のように実行します。

```bash
make clean
make
```

主な生成物は`build/tkv.elf`、`build/tkv.bin`、`build/tkv.hex`です。現在のMakefileはUF2を生成しません。

Debug ProbeのSWDをPico WのSWCLK・SWDIO・GNDへ接続し、Pico Wへ給電した状態で書き込みます。

```bash
make flash
```

このターゲットはOpenOCDの`cmsis-dap.cfg`と`rp2040.cfg`を使用し、書き込み・検証・リセットを行います。

## UARTでの操作

minicomなどでDebug Probeのシリアルポートを開きます。デバイス名は環境に合わせて変更してください。

```bash
minicom -D /dev/ttyACM0 -b 115200
```

ハードウェア・ソフトウェアのフロー制御は両方とも無効にします。
起動時には、次のメッセージが表示されます。

```text
TryKernel 2WD: UART / LED / motor ready
```

### コマンド一覧

短縮操作では、先に `v 30` のようにPWMデューティ比（0〜100）を設定し、
`f`（前進）、`b`（後退）、`r`（右旋回）、`l`（左旋回）で走行を指示します。
`s` は回避動作も解除して即時停止します。各コマンドはEnterで確定します。
初期設定は0で、設定値はリセット・電源断で失われます。
`v` は設定値だけを変更するため、走行中に速度を変更するときも、
`v 40` の後に方向コマンドを入力して反映します。`v 0` だけでは停止しません。
従来の `drive` と同じ加減速・障害物判定を使用し、`f` では自動回避も有効になります。
長いコマンドで指定したデューティ比は `v` の設定値を変更しません。

左右旋回時のPWMは指定値の70%（小数点以下切り捨て）です。
例えば `v 50` では前進・後退が50%、左右旋回が35%になります。
従来の `drive left/right` にも適用します。
自動回避の後退・前進再開は従来の30%、左旋回は21%です。

```text
v 30
f
r
s
```

| コマンド | 内容 |
|---|---|
| `help` / `h` | コマンド一覧 |
| `v 30` | 短縮走行用のPWMデューティ比を設定（0〜100） |
| `f` / `b` / `r` / `l` | 設定済みデューティ比で前進・後退・右旋回・左旋回 |
| `s` | 両輪を即時停止し、回避動作を解除 |
| `status` | LED、UART統計、左右モータの現在値・目標値、PWM比較レジスタ値を表示 |
| `echo hello` | 引数を表示 |
| `print` | 出力テスト |
| `led on` / `led off` / `led blink` | 外付けLED操作 |
| `motor left forward 50` | 左モーターを正転、デューティ指定50 |
| `motor right reverse 30` | 右モーターを逆転、デューティ指定30 |
| `motor left stop` / `motor right stop` | 片側を停止 |
| `motor stop` | 両側のPWMを即時に0へ設定 |
| `drive forward 50` | 両輪を前進 |
| `drive reverse 50` | 両輪を後退 |
| `drive left 40` / `drive right 40` | 左右へ旋回 |
| `drive stop` | 両輪の走行・回避状態を解除して即時停止 |
| `drive forward 30 500` | デューティ30へ加速し、500ms後に減速開始 |
| `i2cscan` | I2Cデバイスのアドレス検索 |
| `distance` | 有効な最新距離と直近5回の移動平均、または診断情報を表示 |
| `gyro` | 識別値とXYZ角速度を1回表示 |
| `gyro 30` | 約100ms間隔で角速度を30回表示 |
| `gyro calibrate` | 静止中の200サンプルからゼロ点補正値を計算 |

数値は回転速度の測定値ではなく、PWMのデューティ指定です。50を指定しても最高回転数の半分になるとは限りません。小さい値ではモーターが始動しない場合もあります。

`drive`の指令では50msごとにPWMデューティを5ポイントずつ変更します。0から20へ約200ms、20から0へ約200msが目安です。逆転時は0まで減速してから逆方向へ加速します。

走行時間をミリ秒で指定すると、指令から指定時間後に減速を開始します。加速時間も指定時間に含み、完全停止までには減速時間が加わります。指定できる時間は0〜60000msです。`drive stop`と`motor stop`は、両輪のPWMデューティ比を即時に0へ設定します。片輪を操作する`motor`指令は従来どおり即時にPWMを変更します。障害物検知・測距失敗による停止は加減速処理をキャンセルして即時にPWMを0へ設定します。
時間指定中はUART受信タスクが待機するため、別のコマンドによる途中停止はできません。距離による自動停止は動作します。短い時間から試し、緊急停止が必要な場合は電源を切れる状態で確認してください。

障害物センサーによる停止・走行禁止は前進にだけ適用します。前進中に最新値が200mm以下になるか測距に失敗すると、両輪を即時停止します。有効な距離が200mmを超えるまで前進は受け付けません。片輪の直接操作でも正転にはこの判定を適用します。

後退・左右旋回（`b`・`r`・`l`、従来の`drive reverse/left/right`）は、障害物の有無や測距失敗にかかわらず開始・継続できます。センサーの読み取りと`distance`表示は継続します。

自動回避では後退後に左旋回し、旋回開始後に有効な距離が200 mmを2回連続で超えたら、旋回を止めて前進を再開します。旋回中に測距に失敗した場合や、約3秒以内に前方が空かなかった場合は停止し、新しい走行指令を待ちます。停止指令 `s` で途中でも回避を解除できます。

### 両輪を前進させる例

最初は車輪を浮かせて回転方向と停止を確認してください。

```text
motor left forward 50
motor right forward 50
```

停止するときは、次を入力します。

```text
motor stop
```

`drive`コマンドは左右輪を続けて設定します。時間を省略した場合は、停止指令などで設定を変えるまで動作を続けます。

### 測距結果の有効性

距離はRangeStatusが有効な結果だけを採用します。`distance`が`invalid range`を表示するときの`raw`は採用しない生の距離、`raw_status`はレジスタ0x0089の下位5ビットです。ST ULDのAPIのRangeStatusとは番号が異なり、raw_status=9が有効（APIでは0）です。無効な結果は移動平均へ加えず、平均をリセットします。無効な測距や通信失敗は「前方が空いている」とは判定しません。

### ジャイロ表示とゼロ点補正

MPU-6050基板のVCCをPicoの3V3 OUT、GNDを共通GND、SDAをGP4、SCLをGP5、AD0をGNDへ接続します。VL53L1XとI²Cバスを共有します。XDA・XCL・INTは未接続です。

- `gyro`：識別情報とXYZの角速度を1回表示
- `gyro 30`：約100ms間隔で30回表示。車体を手で回して値を確認できます。

角速度の単位はmdps（1000 mdps = 1度/秒）です。角度ではありません。ジャイロレンジは±250度/秒で、`gyro calibrate`で静止時の偏りを補正できます。実行時にモーターを即時停止し、約1秒待ってから約2秒間、200サンプルの生データを平均します。補正後は各軸の生データから平均値を差し引き、角速度へ変換します。測定中は基板を動かさないでください。補正値はRAMに保持し、電源断やリセットで消えます。今回の基板は縦向きに取り付け、X軸が車体の上下方向を向いています。左右への旋回は主にX軸で測定します。取り付け向きを変えた場合は旋回軸も確認し直してください。連続表示中はUARTコマンド処理が待機するので、モーターを停止してから実行してください。距離測定と障害物停止は別タスクで継続します。

補正と確認の手順：

```text
gyro calibrate
# 約3秒間、基板・車体を動かさずに待つ
gyro 30
```

実機では補正前のX軸が約+1.2度/秒に偏っていました。補正後は0付近で正負に揺れる状態になり、静止時の偏りが減ることを確認しました。手で左右に回すとX軸の値が正負に反転しました。補正は角速度の偏りを減らすもので、絶対方位や旋回角を求める処理はまだありません。

### UART Heartbeat通信監視とモータ安全停止

PCとPico Wの通信状態を監視するため、UART Heartbeat機能を実装しました。

PCから100ms周期でHeartbeatを送信し、Pico W側では50ms周期のタスクで通信状態を監視します。

Heartbeatが一定時間届かなくなるとタイムアウトを検出し、モータの走行状態を解除して左右のPWMデューティ比を0に設定します。

また、Heartbeat未接続時・タイムアウト中は新しい走行指令を拒否します。

#### 通信仕様

| 項目 | 設定 |
|---|---|
| 通信インターフェース | UART0 |
| 通信速度 | 115200bps / 8N1 |
| Heartbeatデータ | `0x02`（ASCII STX、1バイト） |
| PC送信周期 | 100ms |
| Pico監視周期 | 50ms |
| タイムアウト設定 | 約500ms |
| タイムアウト判定 | 11監視周期 |
| 通信状態 | DISCONNECTED / CONNECTED / TIMEOUT |
| 通信異常時 | 両輪の停止処理、走行指令拒否 |
| 通信復帰時 | 新しい走行指令を受け付ける。以前の走行は自動再開しない |

11周期は550ms相当ですが、Heartbeat受信と監視周期の位相差により、最後の受信からの判定時間は一定ではありません。

#### UART Heartbeatの受信処理

Heartbeatは通常のUARTコマンドとは区別して処理します。

```c
#define HEARTBEAT_CHAR 0x02U
```

`console_input_char()` では、Heartbeat専用バイトを検出した場合、次の処理を実行します。

```c
if(ch == HEARTBEAT_CHAR){
    heartbeat_received();
    return;
}
```

Heartbeat受信時には、通信状態を `HEARTBEAT_CONNECTED` に設定し、経過時間カウンタをリセットします。

Heartbeatはエコーバックせず、通常のコマンド解析にも渡しません。

#### Heartbeat状態遷移

```text
Pico起動
    |
    v
DISCONNECTED
    |
    | Heartbeat受信
    v
CONNECTED
    |
    | 一定時間Heartbeat未受信
    v
TIMEOUT
    |
    | モータ停止
    | 新しい走行指令を拒否
    |
    | Heartbeat再受信
    v
CONNECTED
    |
    | 新しい走行指令がなければ停止維持
    v
走行指令待ち
```

タイムアウトは、通信状態がCONNECTEDからTIMEOUTへ遷移したときに検出します。

同じタイムアウトについて通知を繰り返さず、Heartbeatを再受信するとCONNECTEDへ戻ります。

#### モータ安全停止との連携

Heartbeatタイムアウト時には、次の停止関数を呼び出します。

```c
task_motor_stop_drive();
```

内部では、走行時間管理と障害物回避状態をリセットし、左右モータを停止します。

モータ停止処理では、左右の現在デューティ比と目標デューティ比を0にします。

```c
static void stop_locked(void)
{
    current[0] = current[1] = target[0] = target[1] = 0;
    apply_wheel(0U, 0);
    apply_wheel(1U, 0);
}
```

現在値だけでなく目標値も0にすることで、周期的なランプ制御による意図しない再加速を防ぎます。

さらに、UARTコマンドの `cmd_drive()` と `cmd_motor()` では、走行開始前にHeartbeat状態を確認します。

```c
if(heartbeat_is_connected() == FALSE){
    uart_tx_send("drive: heartbeat disconnected\r\n");
    return;
}
```

停止コマンドはHeartbeat状態に関係なく受け付けます。

50ms周期のモータ制御タスクでもHeartbeat状態を確認し、通信異常時には障害物回避処理を実行せず、停止処理を行います。

通信が復帰しても以前の走行指令は復元されず、新しい走行指令を受けるまで停止状態を維持します。

#### PythonによるHeartbeat試験

Pythonの `pyserial` を使用し、PCからHeartbeatを送信します。

```python
ser.write(b"\x02")
```

送信周期は100msです。

```python
HEARTBEAT_INTERVAL = 0.1
```

送信停止・再開試験では、一定時間Heartbeatを送信した後、送信を停止してタイムアウトを確認しました。

また、連続送信版を使用して、Heartbeat受信中のUART走行コマンドの動作を確認しました。

実行例：

```bash
cd tests/python
python3 -m pip install pyserial
python3 heartbeat.py
```

シリアルポートは実際の環境に合わせて設定します。

同じUARTポートを複数のプログラムから同時に開かないよう注意してください。

#### タイムアウト時間の実測

2026年11月23日に、PCでHeartbeat送信を停止してからPicoのタイムアウト通知を受信するまでを測定しました。

| 測定回 | 検出時間 |
|---|---:|
| 1回目 | 515.0ms |
| 2回目 | 458.2ms |
| 3回目 | 499.9ms |
| 4回目 | 500.3ms |
| **平均** | **493.4ms** |

この値はPC側で観測した時間であり、Pico内部の厳密なタイムアウト判定時間ではありません。

#### Heartbeat・モータ停止の実機テスト

2026年11月29日に、UARTログとモータ内部状態を使って通信断時の停止処理を検証しました。

| テスト項目 | 結果 |
|---|---|
| Heartbeat未接続時の走行指令拒否 | PASS |
| Heartbeat受信中の走行指令許可 | PASS |
| Heartbeat停止によるタイムアウト検出 | PASS |
| タイムアウト後の走行指令拒否 | PASS |
| タイムアウト時の内部モータ状態リセット | PASS |
| Heartbeat再開後の新規走行指令許可 | PASS |
| 通信復帰後の自動再始動防止 | PASS |
| PWM出力波形による停止確認 | 未実施 |
| Heartbeatによる実モータ停止確認 | PASS（2026年12月6日） |

**テスト1：Heartbeat未接続時**

```text
> drive forward 50
drive: heartbeat disconnected
```

**テスト2：Heartbeat受信中**

```text
> drive forward 50
drive: forward 50%

> status
Motor Left : current=50 target=50
Motor Right: current=50 target=50
```

**テスト3：Heartbeatタイムアウト後**

```text
heartbeat: timeout

> drive forward 50
drive: heartbeat disconnected

> status
Motor Left : current=0 target=0
Motor Right: current=0 target=0
```

**テスト4：Heartbeat通信再開後**

新しい走行指令は送信せず、`status` を実行しました。

```text
> status
Motor Left : current=0 target=0
Motor Right: current=0 target=0
```

通信復帰後も、左右モータの現在値と目標値が0のまま維持されていることを確認しました。


#### Heartbeat通信断による実モータ停止試験（2026年12月6日）

車輪を浮かせた状態で、Heartbeat通信断による実モータの
停止動作を確認しました。

| 試験項目 | 結果 |
|---|---|
| Heartbeat受信中、PWM40%で左右の車輪が回転 | PASS |
| Heartbeat停止によるタイムアウト検出 | PASS |
| 左右モータの現在値・目標値が40から0へ変化 | PASS |
| 左右PWM比較値が2499から0へ変化 | PASS |
| タイムアウト時に左右の実モータが停止 | PASS |
| Heartbeat再開後も自動再始動しない | PASS |

通信中：

```text
Motor Left : current=40 target=40
Motor Right: current=40 target=40
PWM Left  B : 2499
PWM Right B : 2499
```

通信断後：

```text
heartbeat: timeout
Motor Left : current=0 target=0
Motor Right: current=0 target=0
PWM Left  B : 0
PWM Right B : 0
```

通信復帰後も、新しい走行指令を送信しなければ
左右の車輪は停止したままでした。

本試験では、車輪を浮かせた状態で通信断時の停止と
通信復帰後の自動再始動防止を確認しました。

床上走行時の停止距離、停止応答時間、通信異常時の
信頼性評価は未実施です。


#### PWM比較レジスタの実機検証（2026年12月4日）

Heartbeat通信断時にPWMの比較値が0になることを、
RP2040のPWM_CCレジスタを読み出して確認しました。

PWM比較値の取得には以下の関数を使用します。

- `pwm_get_level_b()`：PWM_CCのBチャネル比較値を取得
- `motor_get_pwm_levels()`：左右モータのPWM比較値を取得
- `cmd_status()`：取得した値をUARTへ表示

| テスト条件 | 左PWM | 右PWM | 結果 |
|---|---:|---:|---|
| Heartbeat未接続 | 0 | 0 | PASS |
| Heartbeat受信中・50%指令 | 3124 | 3124 | PASS |
| Heartbeatタイムアウト後 | 0 | 0 | PASS |
| Heartbeat再開後・新規走行指令なし | 0 | 0 | PASS |

タイムアウト前：

```text
Motor Left : current=50 target=50
Motor Right: current=50 target=50
PWM Left  B : 3124
PWM Right B : 3124
```

タイムアウト後：

```text
Motor Left : current=0 target=0
Motor Right: current=0 target=0
PWM Left  B : 0
PWM Right B : 0
```

通信復帰後も、PWM比較値が左右とも0を維持することを確認しました。

2026年12月4日の検証はモータ電源を外した状態で実施しました。
その後、12月6日に車輪を浮かせて実モータの停止を確認しています。
PWM出力波形の直接測定は未実施です。

#### 現在の検証範囲と今後の課題

UARTによる通信監視、走行指令の許可・拒否、内部状態のリセット、
PWM比較レジスタの0設定、およびHeartbeat通信断による左右実モータの停止を確認済みです。

ただし、PWM出力波形の実測、床上走行時の停止距離、
通信断から車輪停止までの応答時間および異常条件での信頼性評価は未実施です。

今後は以下を検証します。

- PWM出力の停止確認
- 床上走行時の停止距離
- モータ制御APIからの意図しない再駆動の防止
- Wi-Fi通信へのHeartbeat機能の展開

Heartbeatは通信相手からの定期的な信号を監視する仕組みであり、すべてのハードウェア異常やソフトウェア障害を検出するものではありません。

また、PWMを0にしても車体は慣性で動く可能性があります。実際のロボットの安全性は、ハードウェアを含めた別途の検証が必要です。

## ソフトウェア構成

| ファイル | 役割 |
|---|---|
| `user/usermain.c` | 初期化とUART・LED・距離測定・モーター制御タスクの起動 |
| `user/command.c` | コマンド解析と各操作の呼び出し |
| `user/motor.c` / `user/motor.h` | 左右モーターの方向・デューティ設定・停止 |
| `drivers/pwm.c` / `drivers/pwm.h` | RP2040ハードウェアPWMの設定 |
| `drivers/i2c.c` / `drivers/i2c.h` | RP2040 I2C0ドライバ |
| `drivers/vl53l1x.c` / `drivers/vl53l1x.h` | VL53L1Xの初期化・測距・有効性判定 |
| `drivers/mpu6050.c` / `drivers/mpu6050.h` | ジャイロの読み出し・ゼロ点補正・角速度変換 |
| `drivers/uart.c` | UART0ドライバと受信割り込み |
| `user/task_uartrx.c` | 受信通知を待ち、コンソール入力を処理 |
| `user/uart_tx.c` / `user/task_uarttx.c` | 送信キューと送信タスク |
| `user/task_led.c` | 周期イベントとセマフォを使ったLED制御 |
| `user/task_distance.c` | 約100ms間隔の測距と5点移動平均 |
| `user/task_motor.c` | 50ms周期通知を受けて走行PWMを更新 |
| `kernel/cyclic.c` | 周期イベントの管理 |
| `user/heartbeat.c` / `user/heartbeat.h` | Heartbeat状態管理と50ms周期の通信監視 |
| `user/console.c` | UARTコンソール入力、CR/LF処理、Heartbeat制御バイトの受信 |
| `tests/python/heartbeat.py` | Heartbeatの周期送信・停止・再開とタイムアウト時間の測定 |
| `tests/python/heartbeat_connect.py` | Heartbeatの周期送信 |

アプリケーションで起動するタスクは、UART受信・UART送信・LED・距離測定・モーター制御・Heartbeat監視の6つです。走行指令はUART受信タスクで目標値を設定し、モーター制御タスクでPWMを段階的に変更します。波形の生成はRP2040のPWMハードウェアが継続して行います。

```text
UART受信割り込み → イベント通知 → UART受信タスク → コマンド解析
                                     ├─ drive → モーター目標値
                                     └─ gyro → I²C → 角速度表示・補正

SysTick → 周期ハンドラ → セマフォ通知 → LEDタスク
        └─ 周期ハンドラ → セマフォ通知 → モーター制御タスク → PWM更新

VL53L1X → I²C → 距離測定タスク → 5点移動平均 → distanceコマンド
                         └─ 最新値・有効性 → 障害物停止・前進許可の判定
```

```
UART受信割り込み
    │
    ▼
UART受信タスク
    │
    ▼
console_input_char()
    │
    ├── 0x02 → heartbeat_received()
    │
    └── 通常文字 → コマンド解析

SysTick
    │
    ▼
50ms周期ハンドラ
    │
    ▼
セマフォ通知
    │
    ▼
Heartbeat監視タスク
    │
    ▼
タイムアウト判定
```

LED用の周期ハンドラは100msごとにセマフォを通知します。点滅モードでは10回分の通知を待ち、約1秒ごとにLEDを反転します。周期ハンドラは割り込み内で動作するため、通知だけを行い、LED操作はタスク側で実行します。

## テスト

```bash
make test-cyclic test-mutex test-motor test-range
```

周期イベント、ミューテックス、モーター制御、測距結果の有効性判定のホストテストです。モーターテストでは加減速・0を経由する逆転・障害物停止・測距失敗・停止後の再始動防止を確認します。割り込み・コンテキスト切り替えを模擬してカーネルのロジックを確認します。実際のSysTick割り込みやPWM出力、配線、モーター動作は検証しないため、実機確認も別途行います。

## 実機で確認したことと未確認のこと

- 車輪を浮かせた状態で、`drive forward`の加速と`drive stop`による即時停止を確認
- 測距値200mm以下で、加減速をキャンセルしてPWMが即時に0になることを確認
- VL53L1Xの距離に応じた表示と、5点移動平均の更新を確認
- ジャイロのWHO_AM_I=0x70、ゼロ点補正、手で左右に回したときのX軸の符号反転を確認

床上での加減速・停止距離、自律走行、ジャイロによる旋回角の計算・目標角度での停止は未実施です。PWMを0にしても車体は慣性で進むため、床上試験では停止距離を別途確認します。

## 今後の予定

- 補正済みX軸角速度から旋回角を計算
- 目標角度での旋回停止
- 床上での停止距離と旋回量の確認
- 左右の走行差の調整
- 距離センサーを使った障害物回避
- 通信復帰後の走行再開条件の整備
- Pico WでのWi-Fi通信機能
- ブラウザからの走行操作と通信監視
- Heartbeat通信断から実モータ停止までの応答時間測定
- 床上走行時の停止距離と安全性の確認

## ライセンスと原典

本リポジトリは、[『Interface』2023年7月号](https://interface.cqpub.co.jp/magazine/202307/)に掲載されたTry Kernelを基に、学習目的で修正・機能追加した非公式な派生版です。原著者およびCQ出版社による公式な修正版ではありません。

```text
Copyright (c) 2023 Yuichi Toyoyama
Copyright (c) 2026 kazu025
```

Try Kernel由来のコードと、本リポジトリで追加・変更したコードは、特に記載がない限りMIT Licenseで公開しています。詳細は[LICENSE](LICENSE)と各ソースファイルの表示を確認してください。`boot2.c`など個別のライセンス表示があるファイルには、その条件が適用されます。VL53L1Xの初期設定はSTMicroelectronicsのUltra Lite Driver由来で、`drivers/vl53l1x.c`に記載したBSD 3-Clause Licenseの条件が適用されます。
