package main

import "testing"
func TestReview(t *testing.T){
 d:=Document{Revision:3,Findings:[]Finding{{ID:"a",Decision:"pending"}}}
 if status,_:=review(&d,ReviewInput{3,"a","accepted"});status!=200||d.Revision!=4||d.Findings[0].Decision!="accepted"{t.Fatal(d)}
 if status,_:=review(&d,ReviewInput{4,"a","accepted"});status!=200||d.Revision!=4{t.Fatal(d)}
 if status,_:=review(&d,ReviewInput{3,"a","dismissed"});status!=409||d.Findings[0].Decision!="accepted"{t.Fatal(d)}
}
func TestInvalidReview(t *testing.T){
 d:=Document{Revision:1,Findings:[]Finding{{ID:"a",Decision:"pending"}}}
 if status,_:=review(&d,ReviewInput{1,"a","yes"});status!=400{t.Fatal(status)}
 if status,_:=review(&d,ReviewInput{1,"b","accepted"});status!=404{t.Fatal(status)}
 if d.Revision!=1{t.Fatal(d)}
}
