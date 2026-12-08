package main

import (
 "encoding/json"
 "os"
 "sync"
 "strings"
)

type Finding struct {
 ID string `json:"id"`
 Unit string `json:"unit"`
 Start int `json:"start"`
 End int `json:"end"`
 Anchor string `json:"anchor"`
 Decision string `json:"decision"`
}
type Document struct {
 ID string `json:"id"`
 Title string `json:"title"`
 Revision int `json:"revision"`
 Text string `json:"text"`
 Findings []Finding `json:"findings"`
}
type Workspace struct {
 ID string `json:"id"`
 Name string `json:"name"`
 Documents []Document `json:"documents"`
}
type Summary struct {
 ID string `json:"id"`
 Title string `json:"title"`
 Revision int `json:"revision"`
 Pending int `json:"pending"`
}
type Store struct {
 mu sync.Mutex
 workspaces []Workspace
}
func Load(path string) (*Store,error) {
 raw,err:=os.ReadFile(path); if err!=nil{return nil,err}
 s:=&Store{}; err=json.Unmarshal(raw,&s.workspaces); return s,err
}
func (s *Store) workspace(id string) *Workspace {
 for i:=range s.workspaces {if s.workspaces[i].ID==id{return &s.workspaces[i]}}
 return nil
}
func (s *Store) document(workspace,id string) *Document {
 w:=s.workspace(workspace); if w==nil{return nil}
 for i:=range w.Documents {if w.Documents[i].ID==id{return &w.Documents[i]}}
 return nil
}
func summarize(d Document) Summary {
 n:=0; for _,f:=range d.Findings{if f.Decision=="pending"{n++}}
 return Summary{d.ID,d.Title,d.Revision,n}
}
func matches(d Document,q string) bool {
 q=strings.ToLower(strings.TrimSpace(q)); return strings.Contains(strings.ToLower(d.ID+" "+d.Title),q)
}
