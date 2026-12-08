package main

import "net/http"

type ReviewInput struct {
 Revision int `json:"revision"`
 FindingID string `json:"findingId"`
 Decision string `json:"decision"`
}
func review(d *Document,in ReviewInput) (int,string) {
 if in.Revision<1 || (in.Decision!="pending" && in.Decision!="accepted" && in.Decision!="dismissed") {return http.StatusBadRequest,"invalid_review"}
 for i:=range d.Findings {
  f:=&d.Findings[i]; if f.ID!=in.FindingID {continue}
  if d.Revision!=in.Revision{return http.StatusConflict,"stale"}
  if f.Decision!=in.Decision {f.Decision=in.Decision; d.Revision++}
  return http.StatusOK,""
 }
 return http.StatusNotFound,"not_found"
}
