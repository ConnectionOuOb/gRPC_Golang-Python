#!/usr/bin/env python3
"""Local gRPC calculator sample server."""

from concurrent import futures
import logging
import os
import signal
import sys

import grpc

from proto import calc_pb2
from proto import calc_pb2_grpc


MAX_INPUTS = 32
MAX_INPUT_LENGTH = 256
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 50051

logging.basicConfig(
    level=os.environ.get("GRPC_LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(message)s",
)
LOGGER = logging.getLogger("calc-server")


def _validate_inputs(inputs):
    if len(inputs) > MAX_INPUTS:
        raise ValueError(f"At most {MAX_INPUTS} inputs are allowed")
    for item in inputs:
        if len(item) > MAX_INPUT_LENGTH:
            raise ValueError(f"Each input must be at most {MAX_INPUT_LENGTH} characters")


class CalculatorServicer(calc_pb2_grpc.CalculatorServicer):
    def Calculate(self, request, context):
        try:
            _validate_inputs(request.inputs)
        except ValueError as exc:
            context.abort(grpc.StatusCode.INVALID_ARGUMENT, str(exc))

        outers_list = []
        for input_str in request.inputs:
            outer1 = calc_pb2.Outer()
            inner1 = calc_pb2.Inner()
            inner2 = calc_pb2.Inner()

            for ch in input_str:
                inner1.values.append(float(ord(ch)) / 100.0)
            for ch in input_str:
                inner2.values.append(float(ord(ch)) / 50.0)

            outer1.inners.extend([inner1, inner2])

            outer2 = calc_pb2.Outer()
            inner3 = calc_pb2.Inner()
            inner4 = calc_pb2.Inner()
            inner3.values.extend([1.1, 2.2, 3.3])
            inner4.values.extend([4.4, 5.5])
            outer2.inners.extend([inner3, inner4])
            outers_list.extend([outer1, outer2])

        response = calc_pb2.CalcResponse()
        response.outers.extend(outers_list)
        return response


def _load_server_credentials():
    cert_file = os.environ.get("GRPC_TLS_CERT")
    key_file = os.environ.get("GRPC_TLS_KEY")
    if not cert_file and not key_file:
        return None
    if not cert_file or not key_file:
        raise SystemExit("Both GRPC_TLS_CERT and GRPC_TLS_KEY are required for TLS")
    with open(cert_file, "rb") as cert_handle, open(key_file, "rb") as key_handle:
        return grpc.ssl_server_credentials([(key_handle.read(), cert_handle.read())])


def serve():
    host = os.environ.get("GRPC_HOST", DEFAULT_HOST)
    try:
        port = int(os.environ.get("GRPC_PORT", DEFAULT_PORT))
    except ValueError as exc:
        raise SystemExit("GRPC_PORT must be an integer") from exc
    if port < 1 or port > 65535:
        raise SystemExit("GRPC_PORT must be between 1 and 65535")
    bind = f"{host}:{port}"

    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10),
        options=(
            ("grpc.max_receive_message_length", 1 * 1024 * 1024),
            ("grpc.max_send_message_length", 4 * 1024 * 1024),
        ),
    )
    calc_pb2_grpc.add_CalculatorServicer_to_server(CalculatorServicer(), server)

    credentials = _load_server_credentials()
    if credentials is None:
        if host not in {"127.0.0.1", "localhost", "::1"}:
            raise SystemExit("Refusing insecure bind outside localhost; set GRPC_TLS_CERT and GRPC_TLS_KEY")
        server.add_insecure_port(bind)
        LOGGER.info("Listening insecurely on %s", bind)
    else:
        server.add_secure_port(bind, credentials)
        LOGGER.info("Listening with TLS on %s", bind)

    server.start()

    def _stop(signum, _frame):
        LOGGER.info("Received signal %s, shutting down", signum)
        server.stop(grace=5)

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)
    server.wait_for_termination()


if __name__ == "__main__":
    try:
        serve()
    except Exception:
        LOGGER.exception("Server failed")
        sys.exit(1)
