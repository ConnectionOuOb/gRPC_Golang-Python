# gRPC_Golang-Python

Sample Calculator service: Python gRPC server and Go client.

- [English](README.md)
- [繁體中文](README.zh-TW.md)

## Requirements

- Python 3.11+
- Go 1.25+
- Packages in `requirements.txt` and `go.mod`

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
go mod download
```

Regenerate stubs only if you change `proto/calc.proto`:

```bash
python -m grpc_tools.protoc --proto_path=. --python_out=. --grpc_python_out=. proto/calc.proto
protoc --proto_path=. --go_out=. --go-grpc_out=. proto/calc.proto
```

## Run

Terminal 1:

```bash
python server.py
```

The server binds `127.0.0.1:50051` by default.

Terminal 2:

```bash
go run .
```

Environment:

| Variable | Default | Purpose |
| --- | --- | --- |
| `GRPC_HOST` | `127.0.0.1` | Server bind host |
| `GRPC_PORT` | `50051` | Server bind port |
| `GRPC_ADDR` | `127.0.0.1:50051` | Client target |
| `GRPC_TLS_CERT` / `GRPC_TLS_KEY` | unset | Server TLS files |
| `GRPC_TLS_CA` | unset | Client CA file |

Insecure mode is limited to localhost on both the server and the client. Binding or dialing another address requires TLS files.

## Limits

- At most 32 input strings
- Each string at most 256 characters
- Client RPC timeout: 10 seconds

## Tests

```bash
python -m unittest discover -s tests -v
go test ./...
go build -o /tmp/grpc-client .
```

## License

No license file is included. All rights reserved unless a license is added later.
