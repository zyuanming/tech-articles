package main

import (
	"encoding/json"
	"os"
	"runtime"
)

func snapshot(s []int) []int { return append([]int{}, s...) }

func attempt(f func()) (panicked bool) {
	defer func() {
		if recover() != nil {
			panicked = true
		}
	}()
	f()
	return
}

func add(s []int) []int { return append(s, 99) }

func main() {
	r := map[string]any{"version": runtime.Version(), "os": runtime.GOOS, "arch": runtime.GOARCH}
	{
		a := [4]int{10, 20, 30, 40}
		b := a
		b[0] = 77
		r["array_copy"] = map[string]any{"a": a, "b": b, "same_first": &a[0] == &b[0]}
	}
	for _, limited := range []bool{false, true} {
		a := [4]int{10, 20, 30, 40}
		left, right := a[:2], a[2:]
		if limited {
			left = a[:2:2]
		}
		before := map[string]any{"array": a, "left": snapshot(left), "right": snapshot(right), "left_len": len(left), "left_cap": cap(left), "right_len": len(right), "right_cap": cap(right), "left_same_first": &left[0] == &a[0], "right_same_third": &right[0] == &a[2]}
		out := append(left, 99)
		after := map[string]any{"array": a, "left": snapshot(left), "right": snapshot(right), "out": snapshot(out), "left_len": len(left), "left_cap": cap(left), "out_len": len(out), "out_cap": cap(out), "out_same_first": &out[0] == &a[0]}
		out[0] = 77
		key := "reuse"
		if limited {
			key = "limited"
		}
		r[key] = map[string]any{"before": before, "after": after, "write_out": map[string]any{"array": a, "left": snapshot(left), "right": snapshot(right), "out": snapshot(out)}}
	}
	{
		a := [4]int{10, 20, 30, 40}
		left := a[:2]
		i := 2
		bad := attempt(func() { _ = left[i] })
		wide := left[:3]
		capbad := attempt(func() { _ = a[:2:2][:i+1] })
		r["bounds"] = map[string]any{"index_panics": bad, "reslice": snapshot(wide), "reslice_len": len(wide), "reslice_cap": cap(wide), "limited_reslice_panics": capbad}
	}
	{
		a := [4]int{10, 20, 30, 40}
		left := a[:2:2]
		left[0] = 77
		r["limited_prefix"] = map[string]any{"array": a, "left": snapshot(left), "same_first": &left[0] == &a[0]}
	}
	for _, n := range []int{2, 3} {
		a := [4]int{10, 20, 30, 40}
		left := a[:2]
		right := a[2:]
		vals := []int{91, 92, 93}
		out := append(left, vals[:n]...)
		key := "fits"
		if n == 3 {
			key = "exceeds"
		}
		r[key] = map[string]any{"array": a, "right": snapshot(right), "out": snapshot(out), "out_len": len(out), "out_cap": cap(out), "same_first": &out[0] == &a[0]}
	}
	{
		a := [4]int{10, 20, 30, 40}
		left := a[:2]
		b := make([]int, len(left))
		n := copy(b, left)
		b[0] = 77
		r["copy"] = map[string]any{"array": a, "b": snapshot(b), "n": n, "same_first": &b[0] == &a[0], "len": len(b), "cap": cap(b)}
	}
	{
		x, y := 10, 20
		a := []*int{&x, &y}
		b := make([]*int, len(a))
		copy(b, a)
		sameSlot := &a[0] == &b[0]
		sameTarget := a[0] == b[0]
		*b[0] = 77
		z := 88
		b[0] = &z
		r["pointer_copy"] = map[string]any{"same_slot": sameSlot, "same_target_before": sameTarget, "a_value": *a[0], "b_value": *b[0], "x": x, "z": z}
	}
	{
		a := [4]int{10, 20, 30, 40}
		s := a[:2]
		_ = add(s)
		ignored := map[string]any{"array": a, "len": len(s), "s": snapshot(s)}
		s = add(s)
		r["returned"] = map[string]any{"ignored": ignored, "assigned": map[string]any{"array": a, "len": len(s), "s": snapshot(s)}}
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	if err := enc.Encode(r); err != nil {
		panic(err)
	}
}
