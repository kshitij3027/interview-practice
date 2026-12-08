package main

import (
 "log"
 "net/http"
 "os"
)
func main(){
 s,err:=Load("fixtures/workspaces.json"); if err!=nil{log.Fatal(err)}
 addr:=os.Getenv("ADDR"); if addr==""{addr="127.0.0.1:8080"}
 log.Printf("VeilRoom listening on %s",addr);log.Fatal(http.ListenAndServe(addr,handler(s)))
}
