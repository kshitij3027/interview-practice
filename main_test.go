package main

import (
	"bytes"
	"encoding/json"
	"os"
	"strings"
	"testing"
)

func TestFixtureCatalog(t *testing.T) {
	f, err := os.Open("fixtures/ledger.json")
	if err != nil { t.Fatal(err) }; defer f.Close()
	w, events, err := loadCatalog(f)
	if err != nil || len(w) != 3 || len(events) != 16 { t.Fatalf("warehouses=%d events=%d err=%v", len(w), len(events), err) }
}

func TestConflictingEvent(t *testing.T) {
	data := `{"warehouses":["A"],"events":[{"event_id":"m","warehouse":"A","at":0,"x":0,"y":0,"delta":1},{"event_id":"m","warehouse":"A","at":0,"x":0,"y":0,"delta":2}]}`
	var out bytes.Buffer
	if err := run(strings.NewReader(data), strings.NewReader(""), &out); err == nil || out.Len() != 0 { t.Fatal("conflicting catalog must fail before output") }
}

func TestMissingEventCoordinate(t *testing.T) {
	_, err := parseEvent([]byte(`{"event_id":"m","warehouse":"A","at":0,"y":0,"delta":1}`))
	if err == nil { t.Fatal("missing x must fail") }
}

func TestQueryValidation(t *testing.T) {
	base := `{"query_id":"q","warehouse":"A","at":0,"x0":-1,"y0":0,"x1":1,"y1":1}`
	q, err := parseQuery([]byte(base))
	if err != nil || q.X0 != -1 { t.Fatalf("%+v %v", q, err) }
	for _, raw := range []string{strings.Replace(base, `"at":0`, `"at":null`, 1), strings.Replace(base, `"at":0`, `"at":0.0`, 1), strings.Replace(base, `"at":0`, `"at":true`, 1), strings.Replace(base, `"x1":1`, `"x1":-1`, 1), "", "[]"} {
		if _, err := parseQuery([]byte(raw)); err == nil { t.Errorf("accepted %s", raw) }
	}
}

func TestCLIEnvelope(t *testing.T) {
	catalog, err := os.Open("fixtures/ledger.json"); if err != nil { t.Fatal(err) }; defer catalog.Close()
	queries, err := os.Open("fixtures/audits.jsonl"); if err != nil { t.Fatal(err) }; defer queries.Close()
	var out bytes.Buffer
	if err := run(catalog, queries, &out); err != nil { t.Fatal(err) }
	lines := strings.Split(strings.TrimSuffix(out.String(), "\n"), "\n")
	if len(lines) != 13 { t.Fatalf("got %d rows", len(lines)) }
	for i, line := range lines {
		var r map[string]any
		if err := json.Unmarshal([]byte(line), &r); err != nil { t.Fatal(err) }
		switch i {
		case 8: if r["status"] != "unknown_warehouse" || r["query_id"] != "q8" { t.Fatal(r) }
		case 9,10,12: if r["status"] != "invalid_query" || r["line"] != float64(i+1) { t.Fatal(r) }
		default: if r["query_id"] == nil || r["status"] == nil { t.Fatal(r) }
		}
	}
}
