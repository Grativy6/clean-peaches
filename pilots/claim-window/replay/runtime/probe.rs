// Read-only test driver. model.rs is the unedited PAL 0.1.0 source.
mod room {
    #![allow(dead_code)]
    include!("model.rs");
    pub fn probe(v: V) -> V {
        let mut s = Scene::default().start;
        s[1].v = v;
        drift(s,V(0.,0.,0.),0.5)[1].p
    }
}
use room::{V, Law, Run, Scene};
use std::io::BufRead;
fn emit(v: V, x: f64) {
    println!("{:016x} {:016x} {:016x} {:016x}", v.0.to_bits(),v.1.to_bits(),v.2.to_bits(),x.to_bits());
}
fn main() {
    for raw in std::io::stdin().lock().lines() {
        let s=raw.unwrap();
        if let Some(row)=s.strip_prefix("row ") {
            let mut values=row.split_whitespace().map(|x|f64::from_bits(u64::from_str_radix(x,16).unwrap()));
            let v=V(values.next().unwrap(),values.next().unwrap(),values.next().unwrap());
            assert!(values.next().is_none());
            emit(v,room::probe(v).0);
        } else {
            let mut scene=Scene::default();
            scene.law=match s.as_str() {
                "smooth" => Law::Smooth,
                "off" => Law::Disabled,
                "swap" => Law::Swap,
                t => Law::Turn(t.strip_prefix("turn:").unwrap().parse().unwrap())
            };
            let run=Run::new(scene).unwrap();
            let ev=run.event.unwrap();
            assert_eq!(ev.at.time,0.5);
            assert_eq!(ev.after[1].p,V(0.,0.,0.));
            emit(ev.after[1].v,run.frames[room::LAST][1].p.0);
        }
    }
}
