
import time
import serial

PORT = "/dev/ttyACM0"
BAUDRATE = 115200

HEARTBEAT_INTERVAL = 0.1  # 100ms

with serial.Serial(PORT, BAUDRATE, timeout=0) as ser:
    print("Heartbeat continuous mode (Ctrl+C to exit)")

    next_send = time.monotonic()
    rx_buffer = ""

    try:
        while True:
            now = time.monotonic()

            # 100ms周期でHeartbeatを継続送信
            if now >= next_send:
                ser.write(b"\x02")
                next_send = now + HEARTBEAT_INTERVAL

            # PicoからのUART受信
            available = ser.in_waiting

            if available > 0:
                data = ser.read(available)
                rx_buffer += data.decode("utf-8", errors="replace")

                # 改行まで受信したら1行ずつ表示
                while "\n" in rx_buffer:
                    line, rx_buffer = rx_buffer.split("\n", 1)
                    line = line.rstrip("\r")
                    print(f"[Pico] {line}")

            time.sleep(0.005)

    except KeyboardInterrupt:
        print("\n[PC] Heartbeat stopped")
