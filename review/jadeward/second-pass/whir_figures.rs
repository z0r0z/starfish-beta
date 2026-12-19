use zkm_pcs::whir::compact_params::{compact_whir_config, CompactWhirParameters, COMPACT_MAX_STRIPES};
use zkm_pcs::whir::jagged::{self, DktRadius};
use zkm_pcs::whir::zk;

fn bchks(log_inv_rate: f64, log_n: usize, t: f64, m: usize) -> f64 {
    let rho = 2f64.powf(-log_inv_rate); let s = rho.sqrt(); let n = 2f64.powi(log_n as i32);
    let gamma = 1.0 - s - s / (2.0 * m as f64);
    let gap = (2.0 * t.powi(5) + 3.0 * t * gamma * rho) * n / (3.0 * rho * s) + t / s;
    let list = t / s;
    5.0 * 2130706433f64.log2() - (3.0 * list + gap).log2()
}
fn dkt(log_inv_rate: f64, log_n: usize, m: usize) -> f64 {
    let rho = 2f64.powf(-log_inv_rate); let n = 2f64.powi(log_n as i32);
    let (gap, list) = jagged::dkt_bounds(n * rho, n, DktRadius::Multiplicity(m), 1.0);
    5.0 * 2130706433f64.log2() - (3.0 * list + gap).log2()
}
fn main() {
    let lsh = 21;
    println!("grind credit 28: {:.4}  27: {:.4}", jagged::grind_credit_bits(28), jagged::grind_credit_bits(27));
    println!("== shrink (compact) lsh {lsh}");
    let p = CompactWhirParameters::default();
    let cfg = compact_whir_config(lsh);
    println!("batch_pow {} final_queries {} final_pow {}", cfg.batch_pow_bits, cfg.final_queries, cfg.final_pow_bits);
    let mut log_dim = lsh;
    for (i, r) in cfg.round_parameters.iter().enumerate() {
        let rate = p.queried_log_inv_rates[i];
        let bq = jagged::bits_per_query_johnson(rate, p.johnson_m);
        println!("round {i}: fold {} rate 2^-{rate} domain 2^{} queries {} pow {} ood {} | raw query bits {:.2}", r.folding_factor, log_dim - r.folding_factor + rate, r.num_queries, r.queries_pow_bits, r.ood_samples, bq * r.num_queries as f64);
        for step in 1..=r.folding_factor {
            let ld = log_dim - step; let logn = ld + rate;
            println!("   step {step}: charged {:.2} | newer bound {:.2} | older bound t=3.5 {:.2} | older bound t=1.5 {:.2} | pow {}", jagged::fold_soundness_bits(rate, ld, p.johnson_m), dkt(rate as f64, logn, p.johnson_m), bchks(rate as f64, logn, 3.5, p.johnson_m), bchks(rate as f64, logn, 1.5, p.johnson_m), r.pow_bits[step-1]);
        }
        log_dim -= r.folding_factor;
    }
    for stripes in [6usize, 24, 128, COMPACT_MAX_STRIPES] {
        let raw = jagged::batching_soundness_bits(p.queried_log_inv_rates[0] as f64, lsh - p.folds[0] + p.queried_log_inv_rates[0], p.johnson_m, stripes);
        println!("batching at {stripes} stripes: raw {:.2}", raw);
    }
    println!("== zk compact lsh {lsh}");
    let zp = zk::zk_compact_parameters();
    let zc = zk::zk_compact_whir_config(lsh);
    let stages = zk::zk_stages(&zc, lsh);
    println!("batch_pow {} final_queries {} final_pow {}", zc.batch_pow_bits, zc.final_queries, zc.final_pow_bits);
    for (s, st) in stages.iter().enumerate() {
        let r = &zc.round_parameters[s];
        let bq = zk::bits_per_query_johnson_at(st.log_inv_rate(), zp.johnson_m);
        println!("stage {s}: fold {} rate 2^-{:.4} domain 2^{} queries {} pow {} | raw query bits {:.2}", r.folding_factor, st.log_inv_rate(), st.domain_log, r.num_queries, r.queries_pow_bits, bq * r.num_queries as f64);
        for step in 1..=r.folding_factor {
            let log_len = st.domain_log + r.folding_factor - step;
            println!("   step {step}: charged {:.2} | newer bound {:.2} | older bound t=3.5 {:.2} | pow {}", zk::fold_soundness_bits_at(st.log_inv_rate(), log_len, zp.johnson_m), dkt(st.log_inv_rate(), log_len, zp.johnson_m), bchks(st.log_inv_rate(), log_len, 3.5, zp.johnson_m), r.pow_bits[step-1]);
        }
    }
    for stripes in [6usize, zk::ZK_MAX_STRIPES] {
        println!("zk batching at {stripes} stripes: raw {:.2}", zk::zk_batching_bits(&zc, lsh, zp.johnson_m, stripes));
    }
}
