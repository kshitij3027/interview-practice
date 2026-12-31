package main

import (
 "fmt"
 "reflect"
 "sort"
 "strings"
)

type Item struct {
 ID string `json:"id"`
 Asset string `json:"asset"`
 Seconds int `json:"seconds"`
 Muted bool `json:"muted"`
}
type Screen struct {
 ID string `json:"id"`
 Items []Item `json:"items"`
}
type Campaign struct {
 ID string `json:"id"`
 Revision int `json:"revision"`
 Live []Screen `json:"live"`
 Draft []Screen `json:"draft"`
}

func validateDraft(live, draft []Screen) error {
 if draft == nil || len(draft) != len(live) { return fmt.Errorf("screen set must match live") }
 screens := map[string]bool{}
 for _, s := range live { screens[s.ID] = true }
 seen := map[string]bool{}
 for _, s := range draft {
  if !screens[s.ID] || s.Items == nil { return fmt.Errorf("unknown/duplicate screen or missing items") }
  delete(screens,s.ID)
  for _, p := range s.Items {
   if strings.TrimSpace(p.ID)=="" || seen[p.ID] || strings.TrimSpace(p.Asset)=="" || p.Seconds<1 || p.Seconds>300 { return fmt.Errorf("invalid or duplicate placement") }
   seen[p.ID]=true
  }
 }
 if len(seen)>20000 { return fmt.Errorf("too many placements") }
 return nil
}

func canonical(screens []Screen) []Screen {
 out:=make([]Screen,len(screens))
 for i,s:=range screens { out[i]=Screen{ID:s.ID,Items:append([]Item{},s.Items...)} }
 sort.Slice(out,func(i,j int)bool{return out[i].ID<out[j].ID})
 return out
}
func equalDraft(a,b []Screen) bool { return reflect.DeepEqual(canonical(a),canonical(b)) }
func clone(c Campaign) Campaign { c.Live=canonical(c.Live); c.Draft=canonical(c.Draft); return c }
