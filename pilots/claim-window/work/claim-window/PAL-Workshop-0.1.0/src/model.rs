use std::ops::{Add, Mul, Neg, Sub};
pub const DT: f64 = 0.008;
pub const LAST: usize = 125;
pub const SOLVER: &str = "pal.sphere.1";
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct V(pub f64, pub f64, pub f64);
impl Add for V {
    type Output = Self;
    fn add(self, b: V) -> V {
        V(self.0 + b.0, self.1 + b.1, self.2 + b.2)
    }
}
impl Neg for V {
    type Output = Self;
    fn neg(self) -> V {
        self * (-1.)
    }
}
impl Sub for V {
    type Output = Self;
    fn sub(self, b: V) -> V {
        self + (-b)
    }
}
impl Mul<f64> for V {
    type Output = Self;
    fn mul(self, k: f64) -> V {
        V(self.0 * k, self.1 * k, self.2 * k)
    }
}
impl V {
    pub fn dot(self, b: V) -> f64 {
        self.0 * b.0 + self.1 * b.1 + self.2 * b.2
    }
    pub fn norm(self) -> f64 {
        self.dot(self).sqrt()
    }
    pub fn cross(self, b: V) -> V {
        V(
            self.1 * b.2 - self.2 * b.1,
            self.2 * b.0 - self.0 * b.2,
            self.0 * b.1 - self.1 * b.0,
        )
    }
    pub fn arr(self) -> [f64; 3] {
        [self.0, self.1, self.2]
    }
    pub fn unit(self) -> V {
        self * (1. / self.norm())
    }
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Body {
    pub p: V,
    pub v: V,
    pub m: f64,
    pub r: f64,
}
pub type State = [Body; 2];
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Law {
    Smooth,
    Disabled,
    Swap,
    Turn(f64),
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Scene {
    pub start: State,
    pub g: V,
    pub e: f64,
    pub law: Law,
}
impl Default for Scene {
    fn default() -> Self {
        let b = Body {
            p: V::default(),
            v: V::default(),
            m: 1.,
            r: 0.75,
        };
        Self {
            start: [
                Body {
                    p: V(-3.25, -1., -0.5),
                    v: V(4.5, 0., 0.),
                    ..b
                },
                b,
            ],
            g: V::default(),
            e: 1.,
            law: Law::Smooth,
        }
    }
}
impl Scene {
    pub fn opposite(mut self) -> Scene {
        self.start[0].p.2 *= -1.;
        self
    }
    pub fn validate(self) -> Result<(), String> {
        let [a, b] = self.start;
        for x in [a, b] {
            if !(0.001..=1000.).contains(&x.m)
                || !(0.001..=10.).contains(&x.r)
                || x.v
                    .arr()
                    .into_iter()
                    .chain(x.p.arr())
                    .any(|v| !v.is_finite() || v.abs() > 1000.)
            {
                return Err("body outside room limits".into());
            }
        }
        if self
            .g
            .arr()
            .iter()
            .any(|v| !v.is_finite() || v.abs() > 100.)
            || !(0.0..=1.).contains(&self.e)
        {
            return Err("gravity or restitution outside domain".into());
        }
        if (a.p - b.p).norm() < a.r + b.r {
            return Err("unsupported starting overlap".into());
        }
        match self.law {
            Law::Swap if a.m != b.m || self.e != 1. => {
                Err("swap fixture requires equal masses and e = 1".into())
            }
            Law::Turn(x) if !x.is_finite() || x.abs() > 360. => {
                Err("turn must be finite and within one revolution".into())
            }
            _ => Ok(()),
        }
    }
    // Canonical input bits, so different configurations never silently share a run ID.
    pub fn id(self) -> String {
        let base = Self::default();
        let mut key = String::from("R1");
        let fields = |s: Scene| {
            s.start
                .into_iter()
                .flat_map(|b| b.p.arr().into_iter().chain(b.v.arr()).chain([b.m, b.r]))
                .chain(s.g.arr())
                .chain([s.e])
        };
        for (i, (x, y)) in fields(self).zip(fields(base)).enumerate() {
            if x.to_bits() != y.to_bits() {
                key += &format!("-{i}:{:x}", x.to_bits())
            }
        }
        key + &match self.law {
            Law::Smooth => "".to_string(),
            Law::Disabled => "-off".into(),
            Law::Swap => "-swap".into(),
            Law::Turn(x) => format!("-turn:{:x}", x.to_bits()),
        }
    }
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Contact {
    pub time: f64,
    pub point: V,
    pub n: V,
    pub before: State,
}
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Event {
    pub at: Contact,
    pub impulse: V,
    pub after: State,
    pub applied: bool,
}
#[derive(Clone, Debug, PartialEq)]
pub struct Run {
    pub scene: Scene,
    pub frames: Vec<State>,
    pub event: Option<Event>,
}
fn drift(mut s: State, g: V, t: f64) -> State {
    for b in &mut s {
        b.p = b.p + b.v * t + g * (0.5 * t * t);
        b.v = b.v + g * t;
    }
    s
}
// Common acceleration cancels. The conjugate root avoids loss close to contact.
fn find(s: State, dt: f64) -> Option<f64> {
    let [a, b] = s;
    let d = b.p - a.p;
    let u = b.v - a.v;
    let h = d.dot(u);
    if h >= 0. {
        return None;
    }
    let c = d.dot(d) - (a.r + b.r).powi(2);
    let disc = h * h - u.dot(u) * c;
    if disc <= 0. {
        return None;
    }
    let tau = c.max(0.) / (-h + disc.sqrt());
    if tau <= dt + 2e-14 {
        Some(tau.min(dt))
    } else {
        None
    }
}
impl Contact {
    pub fn incoming(self) -> V {
        self.before[1].v - self.before[0].v
    }
    pub fn ring(self, e: f64) -> (V, V, V) {
        let [a, b] = self.before;
        let u = self.incoming();
        let f = a.m / (a.m + b.m);
        let h = self.n.dot(u);
        let c = (a.v * a.m + b.v * b.m) * (1. / (a.m + b.m)) - self.n * (f * e * h);
        let x = (u - self.n * h) * f;
        (c, x, self.n.cross(x))
    }
    // A candidate conserves momentum and the specified energy loss, even if rough.
    pub fn candidate(self, e: f64, deg: f64) -> V {
        let (c, x, y) = self.ring(e);
        let (s, t) = deg.to_radians().sin_cos();
        c + x * t + y * s
    }
    fn resolve(self, e: f64, law: Law) -> Event {
        let [a, b] = self.before;
        let vn = self.incoming().dot(self.n);
        let j = match law {
            Law::Smooth => self.n * (-(1. + e) * vn / (1. / a.m + 1. / b.m)),
            Law::Disabled => V::default(),
            Law::Swap => (a.v - b.v) * b.m,
            Law::Turn(x) => (self.candidate(e, x) - b.v) * b.m,
        };
        let mut after = [a, b];
        after[0].v = a.v - j * (1. / a.m);
        after[1].v = b.v + j * (1. / b.m);
        Event {
            at: self,
            impulse: j,
            after,
            applied: law != Law::Disabled,
        }
    }
}
impl Run {
    pub fn new(scene: Scene) -> Result<Self, String> {
        scene.validate()?;
        let mut frames = vec![scene.start];
        let mut event = None;
        // Drift from the last discontinuity, never from a rounded drawing frame.
        for k in 1..=LAST {
            let t = k as f64 * DT;
            let t0 = (k - 1) as f64 * DT;
            if event.is_none() {
                if let Some(tau) = find(frames[k - 1], DT) {
                    // Polish once in absolute time to avoid carrying step-boundary roundoff.
                    let sep = scene.start[1].p - scene.start[0].p;
                    let u = scene.start[1].v - scene.start[0].v;
                    let w = sep + u * (t0 + tau);
                    let r = scene.start[0].r + scene.start[1].r;
                    let correction = (w.dot(w) - r * r) / (2. * w.dot(u));
                    let time = if correction.is_finite() {
                        (t0 + tau - correction).clamp(t0, t)
                    } else {
                        t0 + tau
                    };
                    let before = drift(scene.start, scene.g, time);
                    let n = (before[1].p - before[0].p).unit();
                    let at = Contact {
                        time,
                        point: before[0].p + n * before[0].r,
                        n,
                        before,
                    };
                    if at.incoming().dot(n) < 0. {
                        event = Some(at.resolve(scene.e, scene.law));
                    }
                }
            }
            // One pair, common acceleration, no walls. After separation no return is possible.
            frames.push(if let Some(ev) = event {
                drift(ev.after, scene.g, t - ev.at.time)
            } else {
                drift(scene.start, scene.g, t)
            });
        }
        Ok(Self {
            scene,
            frames,
            event,
        })
    }
    pub fn replay(&self) -> Self {
        Self::new(self.scene).expect("validated scene")
    }
}
