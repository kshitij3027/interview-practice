package main

import (
 "encoding/json"
 "net/http/httptest"
 "strings"
 "testing"
)
func fresh(t *testing.T)*Store{t.Helper();s,e:=newStore("fixtures/campaigns.json");if e!=nil{t.Fatal(e)};return s}
func TestNoopAndIsolation(t *testing.T){s:=fresh(t);c,_:=s.get("airport");d:=c.Draft;d[0],d[1]=d[1],d[0];got,code,_:=s.save(c.ID,c.Revision,d);if code!=200||got.Revision!=4{t.Fatal(code,got)};d[0].Items[0].Seconds++;got,code,_=s.save(c.ID,4,d);if code!=200||got.Revision!=5{t.Fatal(code,got)};if _,code,_=s.save(c.ID,4,d);code!=409{t.Fatal(code)};other,_:=s.get("museum");if other.Revision!=1{t.Fatal(other)};if got.Live[0].Items[0].Seconds!=10{t.Fatal("live mutated")}}
func TestDuplicateRejected(t *testing.T){s:=fresh(t);c,_:=s.get("airport");c.Draft[0].Items=append(c.Draft[0].Items,c.Draft[1].Items[0]);if _,code,_:=s.save(c.ID,c.Revision,c.Draft);code!=400{t.Fatal(code)};got,_:=s.get(c.ID);if got.Revision!=4{t.Fatal(got)}}
func TestHTTP(t *testing.T){h:=handler(fresh(t));for _,x:=range []struct{method,path,body string;code int}{{"GET","/api/campaigns","",200},{"GET","/api/campaign?id=airport","",200},{"GET","/api/campaign?id=missing","",404},{"PUT","/api/draft?id=airport","{",400},{"GET","/","",200},{"GET","/app.mjs","",200}}{r:=httptest.NewRecorder();h.ServeHTTP(r,httptest.NewRequest(x.method,x.path,strings.NewReader(x.body)));if r.Code!=x.code{t.Fatal(x.path,r.Code,r.Body.String())};if strings.HasPrefix(x.path,"/api/")&&!json.Valid(r.Body.Bytes()){t.Fatal("invalid JSON")}}}
