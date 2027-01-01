import unittest

import grpc

from proto import calc_pb2
from server import CalculatorServicer, _validate_inputs


class DummyContext:
    def abort(self, code, details):
        raise grpc.RpcError(f"{code}: {details}")


class ValidationTests(unittest.TestCase):
    def test_rejects_too_many_inputs(self):
        with self.assertRaises(ValueError):
            _validate_inputs(["x"] * 33)

    def test_rejects_long_input(self):
        with self.assertRaises(ValueError):
            _validate_inputs(["a" * 257])

    def test_calculate_hello(self):
        servicer = CalculatorServicer()
        response = servicer.Calculate(calc_pb2.CalcRequest(inputs=["hi"]), DummyContext())
        self.assertEqual(len(response.outers), 2)
        self.assertEqual(len(response.outers[0].inners[0].values), 2)

    def test_calculate_rejects_too_many_inputs(self):
        servicer = CalculatorServicer()
        with self.assertRaises(grpc.RpcError):
            servicer.Calculate(calc_pb2.CalcRequest(inputs=["x"] * 33), DummyContext())


if __name__ == "__main__":
    unittest.main()
