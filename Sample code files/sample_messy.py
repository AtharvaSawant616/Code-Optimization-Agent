import os, sys, math

def f(l):
    t = 0
    for i in range(0, len(l)):
        t = t + l[i]
    if len(l) > 0:
        a = t / len(l)
    else:
        a = 0
    return a

def g(x):
    if x >= 90:
        r = "A"
    else:
        if x >= 80:
            r = "B"
        else:
            if x >= 70:
                r = "C"
            else:
                if x >= 60:
                    r = "D"
                else:
                    r = "F"
    return r

def p(d):
    res = []
    for k in d.keys():
        v = d[k]
        s = f(v)
        gr = g(s)
        if gr == "A":
            res.append(k + " passed with honors, average " + str(s))
        else:
            if gr == "F":
                res.append(k + " failed, average " + str(s))
            else:
                res.append(k + " passed, average " + str(s))
    return res

def h(d):
    b = None
    bs = -1
    for k in d.keys():
        s = f(d[k])
        if s > bs:
            bs = s
            b = k
    return b, bs

def w(d, n):
    c = 0
    for k in d.keys():
        if f(d[k]) > n:
            c = c + 1
    return c

if __name__ == "__main__":
    data = {
        "asha": [95, 88, 92],
        "ravi": [72, 65, 70],
        "meena": [55, 40, 62],
        "john": [85, 78, 90],
        "sara": [],
    }
    for line in p(data):
        print(line)
    best, score = h(data)
    print("top student:", best, "with", score)
    print("students above 75:", w(data, 75))
