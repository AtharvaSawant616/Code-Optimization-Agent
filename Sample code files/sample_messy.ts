function f(l: any) {
  var t = 0;
  for (var i = 0; i < l.length; i++) {
    t = t + l[i];
  }
  var a;
  if (l.length > 0) {
    a = t / l.length;
  } else {
    a = 0;
  }
  return a;
}

function g(x: number) {
  var r;
  if (x >= 90) {
    r = "A";
  } else {
    if (x >= 80) {
      r = "B";
    } else {
      if (x >= 70) {
        r = "C";
      } else {
        if (x >= 60) {
          r = "D";
        } else {
          r = "F";
        }
      }
    }
  }
  return r;
}

function p(d: any) {
  var res: string[] = [];
  for (var k in d) {
    var v = d[k];
    var s = f(v);
    var gr = g(s);
    if (gr == "A") {
      res.push(k + " passed with honors, average " + s);
    } else {
      if (gr == "F") {
        res.push(k + " failed, average " + s);
      } else {
        res.push(k + " passed, average " + s);
      }
    }
  }
  return res;
}

function h(d: any) {
  var b = null;
  var bs = -1;
  for (var k in d) {
    var s = f(d[k]);
    if (s > bs) {
      bs = s;
      b = k;
    }
  }
  return [b, bs];
}

function w(d: any, n: number) {
  var c = 0;
  for (var k in d) {
    if (f(d[k]) > n) {
      c = c + 1;
    }
  }
  return c;
}

var data: any = {
  asha: [95, 88, 92],
  ravi: [72, 65, 70],
  meena: [55, 40, 62],
  john: [85, 78, 90],
  sara: [],
};

var lines = p(data);
for (var i = 0; i < lines.length; i++) {
  console.log(lines[i]);
}
var best = h(data);
console.log("top student:", best[0], "with", best[1]);
console.log("students above 75:", w(data, 75));
