package main

type Event struct {
	ID, Warehouse string
	At, X, Y, Delta int64
}

type Query struct {
	ID, Warehouse string
	At, X0, Y0, X1, Y1 int64
}

type Answer struct {
	Status string
	NetUnits, PositiveCells, NegativeCells int64
}

func Assess(events []Event, queries []Query) []Answer {
	answers := make([]Answer, len(queries))
	for i := range answers {
		answers[i].Status = "not_implemented"
	}
	return answers
}
