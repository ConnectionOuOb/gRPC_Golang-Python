# gRPC_Golang-Python

Calculator 範例服務：Python gRPC 伺服器與 Go 用戶端。

- [English](README.md)
- [繁體中文](README.zh-TW.md)

## 需求

- Python 3.11+
- Go 1.25+
- `requirements.txt` 與 `go.mod` 所列套件

## 安裝

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
go mod download
```

只有在修改 `proto/calc.proto` 時才需要重新產生程式碼：

```bash
python -m grpc_tools.protoc --proto_path=. --python_out=. --grpc_python_out=. proto/calc.proto
protoc --proto_path=. --go_out=. --go-grpc_out=. proto/calc.proto
```

## 執行

終端機 1：

```bash
python server.py
```

伺服器預設綁定 `127.0.0.1:50051`。

終端機 2：

```bash
go run .
```

環境變數：

| 變數 | 預設值 | 用途 |
| --- | --- | --- |
| `GRPC_HOST` | `127.0.0.1` | 伺服器綁定位址 |
| `GRPC_PORT` | `50051` | 伺服器埠號 |
| `GRPC_ADDR` | `127.0.0.1:50051` | 用戶端目標 |
| `GRPC_TLS_CERT` / `GRPC_TLS_KEY` | 未設定 | 伺服器 TLS 憑證 |
| `GRPC_TLS_CA` | 未設定 | 用戶端 CA 憑證 |

未加密模式在伺服器與用戶端都僅允許 localhost。若要綁定或連線其他位址，必須提供 TLS 檔案。

## 限制

- 最多 32 筆輸入字串
- 每筆最多 256 字元
- 用戶端 RPC 逾時 10 秒

## 測試

```bash
python -m unittest discover -s tests -v
go test ./...
go build -o /tmp/grpc-client .
```

## 授權

本儲存庫未附授權檔。在另行加入授權之前，保留所有權利。
