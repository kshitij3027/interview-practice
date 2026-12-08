package main

import (
 "testing"
 "net/http/httptest"
 "net/http"
 "strings"
 "io"
 "encoding/json"
)
func fresh(t *testing.T)*httptest.Server{t.Helper();s,err:=Load("fixtures/workspaces.json");if err!=nil{t.Fatal(err)};srv:=httptest.NewServer(handler(s));t.Cleanup(srv.Close);return srv}
func call(t *testing.T,s *httptest.Server,method,path,body string)(int,string){t.Helper();r,err:=http.NewRequest(method,s.URL+path,strings.NewReader(body));if err!=nil{t.Fatal(err)};r.Header.Set("Content-Type","application/json");res,err:=s.Client().Do(r);if err!=nil{t.Fatal(err)};defer res.Body.Close();b,err:=io.ReadAll(res.Body);if err!=nil{t.Fatal(err)};return res.StatusCode,string(b)}
func TestList(t *testing.T){s:=fresh(t);status,b:=call(t,s,"GET","/api/documents?workspace=north&q=%20ACCOUNT%20","");var rows []Summary;if status!=200||json.Unmarshal([]byte(b),&rows)!=nil||len(rows)!=1||rows[0].ID!="D-02"||rows[0].Pending!=1{t.Fatal(status,b)}}
func TestIsolation(t *testing.T){s:=fresh(t);status,b:=call(t,s,"GET","/api/document?workspace=north&id=D-90","");if status!=404||strings.Contains(b,"Internal"){t.Fatal(status,b)};status,b=call(t,s,"GET","/api/document?workspace=south&id=D-01","");if status!=200||!strings.Contains(b,"Vendor transcript"){t.Fatal(status,b)}}
func TestReviewHTTP(t *testing.T){s:=fresh(t);p:="/api/review?workspace=south&id=D-01";status,b:=call(t,s,"POST",p,`{"revision":1,"findingId":"V-1","decision":"accepted"}`);if status!=200||!strings.Contains(b,`"revision":2`){t.Fatal(status,b)};status,b=call(t,s,"POST",p,`{"revision":1,"findingId":"V-1","decision":"dismissed"}`);if status!=409||!strings.Contains(b,`"revision":2`){t.Fatal(status,b)};status,b=call(t,s,"GET","/api/documents?workspace=south","");if status!=200||!strings.Contains(b,`"pending":0`){t.Fatal(status,b)}}
func TestMalformedAndStatic(t *testing.T){s:=fresh(t);status,_:=call(t,s,"POST","/api/review?workspace=south&id=D-01",`{"revision":1.2}`);if status!=400{t.Fatal(status)};status,b:=call(t,s,"GET","/","");if status!=200||!strings.Contains(b,"VeilRoom"){t.Fatal(status,b)};status,b=call(t,s,"GET","/app.mjs","");if status!=200||!strings.Contains(b,"refreshList"){t.Fatal(status,b)}}
