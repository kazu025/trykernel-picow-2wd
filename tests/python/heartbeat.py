
#
# 5秒ごとに、heartbeat信号を送る・停止するを
# 繰り返す。
#
import time
import serial

PORT = "/dev/ttyACM0"  # 実際のポート名に変更
BAUDRATE = 115200

HEARTBEAT_INTERVAL = 0.1   # 100ms
PHASE_DURATION = 5.0       # 5秒ごとに送信/停止

with serial.Serial(PORT, BAUDRATE, timeout=0) as ser:
    print("Heartbeat test start (Ctrl+C to exit)")

    sending = True
    now = time.monotonic()
    next_send = now
    next_switch = now + PHASE_DURATION


    try:
        rx_buffer = ""
        pause_time = None
        while True:
            now = time.monotonic()

            # 送信・停止状態を5秒ごとに切り替える
            if now >= next_switch:
                sending = not sending
                next_switch = now + PHASE_DURATION

                if sending:
                    print("\n[PC] Heartbeat RESUME")
                    next_send = now
                    pause_time = None
                else:
                    print("\n[PC] Heartbeat PAUSE")
                    pause_time = now

            # 送信中は100ms周期でHeartbeat専用制御バイトを送る
            if sending and now >= next_send:
                ser.write(b"\x02")
                next_send = now + HEARTBEAT_INTERVAL

            # PicoからのUART受信
            available = ser.in_waiting

            if available > 0:
                data = ser.read(available)

                # 受信文字列をバッファへ追加
                rx_buffer += data.decode("utf-8", errors="replace")

                # 改行まで受信したら1行ずつ処理
                while "\n" in rx_buffer:
                    line, rx_buffer = rx_buffer.split("\n", 1)
                    line = line.rstrip("\r")

                    print(f"[Pico] {line}")

                    # タイムアウト通知を検出
                    if "heartbeat: timeout" in line:

                        print(f"[DEBUG] pause_time = {pause_time}")

                        if pause_time is not None:
                            elapsed_ms = (time.monotonic() - pause_time) * 1000.0
                            print(f"[PC] Timeout detected: {elapsed_ms:.1f} ms")

                            pause_time = None

            time.sleep(0.005)

    except KeyboardInterrupt:
        print("\n[PC] Heartbeat test finished")
