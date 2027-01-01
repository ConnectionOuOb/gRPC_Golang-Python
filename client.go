package main

import (
	"context"
	"crypto/tls"
	"crypto/x509"
	"fmt"
	"log"
	"net"
	"os"
	"strings"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials"
	"google.golang.org/grpc/credentials/insecure"

	pb "ConnectgRPC/proto"
)

func isLoopbackAddr(addr string) bool {
	host := addr
	if h, _, err := net.SplitHostPort(addr); err == nil {
		host = h
	}
	host = strings.Trim(host, "[]")
	if host == "localhost" {
		return true
	}
	ip := net.ParseIP(host)
	return ip != nil && ip.IsLoopback()
}

func clientCreds(addr string) (credentials.TransportCredentials, error) {
	caFile := os.Getenv("GRPC_TLS_CA")
	if caFile == "" {
		if !isLoopbackAddr(addr) {
			return nil, fmt.Errorf("refusing insecure client connection to non-localhost address %s; set GRPC_TLS_CA", addr)
		}
		return insecure.NewCredentials(), nil
	}
	pem, err := os.ReadFile(caFile)
	if err != nil {
		return nil, err
	}
	pool := x509.NewCertPool()
	if !pool.AppendCertsFromPEM(pem) {
		return nil, fmt.Errorf("failed to parse CA certificate")
	}
	return credentials.NewTLS(&tls.Config{RootCAs: pool, MinVersion: tls.VersionTLS12}), nil
}

func main() {
	addr := os.Getenv("GRPC_ADDR")
	if addr == "" {
		addr = "127.0.0.1:50051"
	}

	creds, err := clientCreds(addr)
	if err != nil {
		log.Fatalf("TLS setup failed: %v", err)
	}

	conn, err := grpc.NewClient(addr, grpc.WithTransportCredentials(creds))
	if err != nil {
		log.Fatalf("connect failed: %v", err)
	}
	defer conn.Close()

	client := pb.NewCalculatorClient(conn)
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	resp, err := client.Calculate(ctx, &pb.CalcRequest{Inputs: []string{"hello", "world"}})
	if err != nil {
		log.Fatalf("calculate failed: %v", err)
	}

	for i, outer := range resp.Outers {
		fmt.Printf("Outer %d:\n", i)
		for j, inner := range outer.Inners {
			fmt.Printf("  Inner %d: %v\n", j, inner.Values)
		}
	}
}
