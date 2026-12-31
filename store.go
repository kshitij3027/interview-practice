package main

import (
 "encoding/json"
 "os"
 "sort"
 "sync"
)

type Store struct { mu sync.Mutex; campaigns map[string]Campaign }
func newStore(path string) (*Store,error) {
 b,err:=os.ReadFile(path); if err!=nil{return nil,err}
 var rows []Campaign; if err=json.Unmarshal(b,&rows);err!=nil{return nil,err}
 s:=&Store{campaigns:map[string]Campaign{}}
 for _,c:=range rows { if err=validateDraft(c.Live,c.Draft);err!=nil{return nil,err};s.campaigns[c.ID]=clone(c) }
 return s,nil
}
func (s *Store) ids() []string {
 s.mu.Lock();defer s.mu.Unlock()
 ids:=make([]string,0,len(s.campaigns));for id:=range s.campaigns{ids=append(ids,id)};sort.Strings(ids);return ids
}
func (s *Store) get(id string) (Campaign,bool) {
 s.mu.Lock();defer s.mu.Unlock(); c,ok:=s.campaigns[id];return clone(c),ok
}
func (s *Store) save(id string, rev int, draft []Screen) (Campaign,int,string) {
 s.mu.Lock();defer s.mu.Unlock()
 c,ok:=s.campaigns[id];if !ok{return Campaign{},404,"unknown campaign"}
 if err:=validateDraft(c.Live,draft);err!=nil{return c,400,err.Error()}
 if rev!=c.Revision{return c,409,"stale draft"}
 if !equalDraft(c.Draft,draft){c.Draft=canonical(draft);c.Revision++;s.campaigns[id]=c}
 return clone(c),200,""
}
