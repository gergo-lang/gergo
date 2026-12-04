// SPDX-License-Identifier: MPL-2.0

package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
)

const symbol = "parseDescriptor"

func body(source []byte) (int, int, error) {
	files := token.NewFileSet()
	file, err := parser.ParseFile(files, "parser.go", source, parser.SkipObjectResolution)
	if err != nil {
		return 0, 0, err
	}
	for _, declaration := range file.Decls {
		function, ok := declaration.(*ast.FuncDecl)
		if ok && function.Recv == nil && function.Name.Name == symbol && function.Body != nil {
			return files.Position(function.Body.Lbrace).Offset + 1, files.Position(function.Body.Rbrace).Offset, nil
		}
	}
	return 0, 0, fmt.Errorf("function %s was not found", symbol)
}

func run(mode string, source, input []byte) error {
	start, end, err := body(source)
	if err != nil {
		return err
	}
	if mode == "replace" {
		var edit struct {
			Body string `json:"body"`
		}
		if err := json.Unmarshal(input, &edit); err != nil {
			return err
		}
		input = bytes.Join([][]byte{source[:start], []byte(edit.Body), source[end:]}, nil)
	}
	newStart, newEnd, err := body(input)
	if err != nil {
		return err
	}
	if !bytes.Equal(source[:start], input[:newStart]) || !bytes.Equal(source[end:], input[newEnd:]) {
		return fmt.Errorf("edit changes code outside %s", symbol)
	}
	if mode == "replace" {
		_, err = os.Stdout.Write(input)
	}
	return err
}

func main() {
	if len(os.Args) != 4 || (os.Args[1] != "check" && os.Args[1] != "replace") {
		fmt.Fprintln(os.Stderr, "usage: symbol-edit check|replace original input")
		os.Exit(2)
	}
	source, err := os.ReadFile(os.Args[2])
	if err == nil {
		var input []byte
		input, err = os.ReadFile(os.Args[3])
		if err == nil {
			err = run(os.Args[1], source, input)
		}
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
