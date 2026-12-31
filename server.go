package main

import (
 "encoding/json"
 "io"
 "log"
 "net/http"
)
func reply(w http.ResponseWriter,code int,v any){w.Header().Set("Content-Type","application/json");w.WriteHeader(code);_ = json.NewEncoder(w).Encode(v)}
func failure(w http.ResponseWriter,code int,msg string){reply(w,code,map[string]string{"error":msg})}
func decode(w http.ResponseWriter,r *http.Request,v any) error {
 d:=json.NewDecoder(http.MaxBytesReader(w,r.Body,8<<20));d.DisallowUnknownFields();if err:=d.Decode(v);err!=nil{return err};var extra any;if err:=d.Decode(&extra);err!=io.EOF{return &json.SyntaxError{}};return nil
}
func handler(s *Store) http.Handler {
 m:=http.NewServeMux()
 m.HandleFunc("GET /api/campaigns",func(w http.ResponseWriter,r *http.Request){reply(w,200,s.ids())})
 m.HandleFunc("GET /api/campaign",func(w http.ResponseWriter,r *http.Request){c,ok:=s.get(r.URL.Query().Get("id"));if !ok{failure(w,404,"unknown campaign");return};reply(w,200,c)})
 m.HandleFunc("PUT /api/draft",func(w http.ResponseWriter,r *http.Request){
  var req struct{Revision int `json:"revision"`;Draft []Screen `json:"draft"`}
  if decode(w,r,&req)!=nil || req.Revision<1{failure(w,400,"invalid draft request");return}
  c,code,msg:=s.save(r.URL.Query().Get("id"),req.Revision,req.Draft)
  if code!=200{reply(w,code,map[string]any{"error":msg,"revision":c.Revision});return};reply(w,200,c)
 })
 m.Handle("/",http.FileServer(http.Dir("web")));return m
}
func main(){s,err:=newStore("fixtures/campaigns.json");if err!=nil{log.Fatal(err)};log.Println("http://127.0.0.1:8080");log.Fatal(http.ListenAndServe("127.0.0.1:8080",handler(s)))}
