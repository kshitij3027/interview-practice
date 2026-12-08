package main

import (
 "encoding/json"
 "net/http"
 "sort"
 "io"
)

func send(w http.ResponseWriter,status int,value any) {
 w.Header().Set("Content-Type","application/json; charset=utf-8")
 w.WriteHeader(status); _=json.NewEncoder(w).Encode(value)
}
func fail(w http.ResponseWriter,status int,code string){send(w,status,map[string]string{"error":code})}
func handler(s *Store) http.Handler {
 mux:=http.NewServeMux()
 mux.HandleFunc("GET /api/workspaces",func(w http.ResponseWriter,r *http.Request){
  s.mu.Lock(); defer s.mu.Unlock()
  out:=make([]map[string]string,0)
  for _,ws:=range s.workspaces{out=append(out,map[string]string{"id":ws.ID,"name":ws.Name})}
  send(w,200,out)
 })
 mux.HandleFunc("GET /api/documents",func(w http.ResponseWriter,r *http.Request){
  s.mu.Lock(); defer s.mu.Unlock()
  ws:=s.workspace(r.URL.Query().Get("workspace")); if ws==nil{fail(w,404,"not_found");return}
  out:=make([]Summary,0)
  for _,d:=range ws.Documents {if matches(d,r.URL.Query().Get("q")){out=append(out,summarize(d))}}
  sort.Slice(out,func(i,j int)bool{return out[i].ID<out[j].ID});send(w,200,out)
 })
 mux.HandleFunc("GET /api/document",func(w http.ResponseWriter,r *http.Request){
  s.mu.Lock(); defer s.mu.Unlock()
  d:=s.document(r.URL.Query().Get("workspace"),r.URL.Query().Get("id")); if d==nil{fail(w,404,"not_found");return}
  send(w,200,d)
 })
 mux.HandleFunc("POST /api/review",func(w http.ResponseWriter,r *http.Request){
  s.mu.Lock(); defer s.mu.Unlock()
  d:=s.document(r.URL.Query().Get("workspace"),r.URL.Query().Get("id")); if d==nil{fail(w,404,"not_found");return}
  var in ReviewInput; dec:=json.NewDecoder(http.MaxBytesReader(w,r.Body,65536)); dec.DisallowUnknownFields()
  if dec.Decode(&in)!=nil || dec.Decode(new(any))!=io.EOF {fail(w,400,"invalid_json");return}
  status,code:=review(d,in)
  if status!=200 {send(w,status,map[string]any{"error":code,"revision":d.Revision});return}
  send(w,200,d)
 })
 mux.Handle("GET /",http.FileServer(http.Dir("web")))
 return mux
}
