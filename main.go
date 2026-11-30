package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"regexp"
)

var idPattern = regexp.MustCompile(`^[A-Za-z0-9_-]{1,48}$`)

type record map[string]json.RawMessage

func identifier(r record, key string) (string, error) {
	var v string
	if json.Unmarshal(r[key], &v) != nil || !idPattern.MatchString(v) {
		return "", fmt.Errorf("invalid %s", key)
	}
	return v, nil
}

func number(r record, key string, lo, hi int64) (int64, error) {
	var v int64
	raw := r[key]
	if bytes.Equal(bytes.TrimSpace(raw), []byte("null")) || json.Unmarshal(raw, &v) != nil || v < lo || v > hi {
		return 0, fmt.Errorf("invalid %s", key)
	}
	return v, nil
}

func parseEvent(raw []byte) (Event, error) {
	var r record
	var e Event
	if err := json.Unmarshal(raw, &r); err != nil { return e, err }
	var err error
	if e.ID, err = identifier(r, "event_id"); err != nil { return e, err }
	if e.Warehouse, err = identifier(r, "warehouse"); err != nil { return e, err }
	if e.At, err = number(r, "at", 0, 1000000000000); err != nil { return e, err }
	if e.X, err = number(r, "x", -1000000000, 1000000000); err != nil { return e, err }
	if e.Y, err = number(r, "y", -1000000000, 1000000000); err != nil { return e, err }
	if e.Delta, err = number(r, "delta", -1000000, 1000000); err != nil { return e, err }
	if e.Delta == 0 { return e, fmt.Errorf("zero delta") }
	return e, nil
}

func loadCatalog(in io.Reader) (map[string]bool, []Event, error) {
	var c struct {
		Warehouses []string `json:"warehouses"`
		Events []json.RawMessage `json:"events"`
	}
	data, err := io.ReadAll(in)
	if err != nil { return nil, nil, err }
	if err = json.Unmarshal(data, &c); err != nil { return nil, nil, err }
	if c.Warehouses == nil || c.Events == nil { return nil, nil, fmt.Errorf("missing catalog arrays") }
	warehouses := make(map[string]bool)
	for _, w := range c.Warehouses {
		if !idPattern.MatchString(w) || warehouses[w] { return nil, nil, fmt.Errorf("invalid or duplicate warehouse %q", w) }
		warehouses[w] = true
	}
	seen := make(map[string]Event)
	var events []Event
	for i, raw := range c.Events {
		e, err := parseEvent(raw)
		if err != nil { return nil, nil, fmt.Errorf("event %d: %w", i+1, err) }
		if !warehouses[e.Warehouse] { return nil, nil, fmt.Errorf("unknown warehouse %q", e.Warehouse) }
		if previous, exists := seen[e.ID]; exists {
			if previous != e { return nil, nil, fmt.Errorf("conflicting event %q", e.ID) }
			continue
		}
		seen[e.ID] = e
		events = append(events, e)
	}
	return warehouses, events, nil
}

func parseQuery(raw []byte) (Query, error) {
	var r record
	var q Query
	if err := json.Unmarshal(raw, &r); err != nil { return q, err }
	var err error
	if q.ID, err = identifier(r, "query_id"); err != nil { return q, err }
	if q.Warehouse, err = identifier(r, "warehouse"); err != nil { return q, err }
	if q.At, err = number(r, "at", 0, 1000000000000); err != nil { return q, err }
	for _, item := range []struct{ key string; dst *int64 }{{"x0", &q.X0}, {"y0", &q.Y0}, {"x1", &q.X1}, {"y1", &q.Y1}} {
		if *item.dst, err = number(r, item.key, -1000000000, 1000000001); err != nil { return q, err }
	}
	if q.X0 >= q.X1 || q.Y0 >= q.Y1 { return q, fmt.Errorf("empty or reversed rectangle") }
	return q, nil
}

func run(catalog, input io.Reader, out io.Writer) error {
	warehouses, events, err := loadCatalog(catalog)
	if err != nil { return err }
	var queries []Query
	var slots []int
	var rows []map[string]any
	scan := bufio.NewScanner(input)
	scan.Buffer(make([]byte, 4096), 128*1024)
	for scan.Scan() {
		q, err := parseQuery(scan.Bytes())
		if err != nil {
			rows = append(rows, map[string]any{"status":"invalid_query", "line":len(rows)+1})
		} else if !warehouses[q.Warehouse] {
			rows = append(rows, map[string]any{"status":"unknown_warehouse", "query_id":q.ID})
		} else {
			slots = append(slots, len(rows))
			queries = append(queries, q)
			rows = append(rows, map[string]any{"query_id":q.ID})
		}
	}
	if err := scan.Err(); err != nil { return err }
	answers := Assess(events, queries)
	if len(answers) != len(queries) { return fmt.Errorf("incorrect answer count") }
	for i, a := range answers {
		r := rows[slots[i]]
		r["status"] = a.Status
		if a.Status == "ok" {
			r["net_units"], r["positive_cells"], r["negative_cells"] = a.NetUnits, a.PositiveCells, a.NegativeCells
		}
	}
	enc := json.NewEncoder(out)
	for _, row := range rows {
		if err := enc.Encode(row); err != nil { return err }
	}
	return nil
}

func execute(args []string) error {
	if len(args) != 2 { return fmt.Errorf("usage: binsight LEDGER.json AUDITS.jsonl") }
	catalog, err := os.Open(args[0]); if err != nil { return err }; defer catalog.Close()
	queries, err := os.Open(args[1]); if err != nil { return err }; defer queries.Close()
	return run(catalog, queries, os.Stdout)
}

func main() {
	if err := execute(os.Args[1:]); err != nil { fmt.Fprintln(os.Stderr, err); os.Exit(1) }
}
