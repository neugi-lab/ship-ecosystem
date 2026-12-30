//! Proof of Done (PoD) by NeuGI, Rust edition. An agent saying "done"
//! is cheap. PoD makes the claim provable: SHA-256 of every file in a
//! manifest, the manifest hash signed with Ed25519 (ring). One byte
//! changed afterwards and verification fails, naming the file.

use ring::rand::SystemRandom;
use ring::signature::{Ed25519KeyPair, KeyPair, UnparsedPublicKey, ED25519};
use serde_json::{json, Value};
use std::path::{Path, PathBuf};

fn fail(msg: &str) -> ! {
    eprintln!("pod: {msg}");
    std::process::exit(1);
}

fn canonical_manifest(title: &str, files: &Value) -> Value {
    json!({
        "format": "neugi-pod/1",
        "title": title,
        "created_unix": shipcore::now_unix(),
        "files": files,
    })
}

fn manifest_hash(manifest: &Value) -> String {
    // Hash over the canonical content without the hash field itself.
    let mut content = manifest.clone();
    if let Some(obj) = content.as_object_mut() {
        obj.remove("manifest_sha256");
    }
    shipcore::sha256_hex(serde_json::to_string(&content).unwrap().as_bytes())
}

fn build_manifest(dir: &Path, title: &str) -> Value {
    let rels = shipcore::walk_files(dir).unwrap_or_else(|e| fail(&e));
    let mut files = serde_json::Map::new();
    for rel in &rels {
        let full = dir.join(rel);
        let hash = shipcore::sha256_file(&full).unwrap_or_else(|e| fail(&e.to_string()));
        let size = std::fs::metadata(&full).map(|m| m.len()).unwrap_or(0);
        files.insert(
            rel.to_string_lossy().replace('\\', "/"),
            json!({"sha256": hash, "bytes": size}),
        );
    }
    let mut manifest = canonical_manifest(title, &Value::Object(files));
    let hash = manifest_hash(&manifest);
    manifest["manifest_sha256"] = json!(hash);
    manifest
}

fn load_json(path: &Path) -> Value {
    let text = std::fs::read_to_string(path)
        .unwrap_or_else(|e| fail(&format!("read {}: {e}", path.display())));
    serde_json::from_str(&text).unwrap_or_else(|e| fail(&format!("parse {}: {e}", path.display())))
}

fn keygen(prefix: &Path) {
    let rng = SystemRandom::new();
    let pkcs8 = Ed25519KeyPair::generate_pkcs8(&rng).unwrap_or_else(|_| fail("keygen failed"));
    let pair = Ed25519KeyPair::from_pkcs8(pkcs8.as_ref()).unwrap();
    let key_path = prefix.with_extension("key");
    let pub_path = prefix.with_extension("pub");
    std::fs::write(&key_path, shipcore::hex(pkcs8.as_ref())).unwrap();
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        let _ = std::fs::set_permissions(&key_path, std::fs::Permissions::from_mode(0o600));
    }
    std::fs::write(&pub_path, shipcore::hex(pair.public_key().as_ref())).unwrap();
    println!(
        "{}",
        json!({"ok": true, "key": key_path.display().to_string(),
               "pub": pub_path.display().to_string(),
               "public_key": shipcore::hex(pair.public_key().as_ref())})
    );
}

fn sign(manifest_path: &Path, key_path: &Path, out: &Path) {
    let manifest = load_json(manifest_path);
    let expected = manifest["manifest_sha256"].as_str().unwrap_or("");
    if manifest_hash(&manifest) != expected {
        fail("manifest hash mismatch; refusing to sign a tampered manifest");
    }
    let key_hex = std::fs::read_to_string(key_path).unwrap_or_else(|e| fail(&e.to_string()));
    let key_bytes = shipcore::unhex(key_hex.trim()).unwrap_or_else(|| fail("bad key file"));
    let pair = Ed25519KeyPair::from_pkcs8(&key_bytes).unwrap_or_else(|_| fail("bad Ed25519 key"));
    let sig = pair.sign(expected.as_bytes());
    let record = json!({
        "format": "neugi-pod-sig/1",
        "manifest_sha256": expected,
        "public_key": shipcore::hex(pair.public_key().as_ref()),
        "signature": shipcore::hex(sig.as_ref()),
        "signed_unix": shipcore::now_unix(),
    });
    shipcore::atomic_write(out, serde_json::to_string_pretty(&record).unwrap().as_bytes()).unwrap();
    println!("{}", json!({"ok": true, "sig": out.display().to_string(), "manifest_sha256": expected}));
}

fn verify(dir: &Path, manifest_path: &Path) -> bool {
    let manifest = load_json(manifest_path);
    if manifest_hash(&manifest) != manifest["manifest_sha256"].as_str().unwrap_or("") {
        println!("{}", json!({"ok": false, "error": "manifest itself was tampered"}));
        return false;
    }
    let declared = manifest["files"].as_object().cloned().unwrap_or_default();
    let actual = shipcore::walk_files(dir).unwrap_or_else(|e| fail(&e));
    let mut problems = Vec::new();
    for (rel, meta) in &declared {
        let full = dir.join(rel);
        if !full.is_file() {
            problems.push(json!({"file": rel, "problem": "missing"}));
        } else {
            let hash = shipcore::sha256_file(&full).unwrap_or_default();
            if hash != meta["sha256"].as_str().unwrap_or("") {
                problems.push(json!({"file": rel, "problem": "changed"}));
            }
        }
    }
    for rel in &actual {
        let key = rel.to_string_lossy().replace('\\', "/");
        if !declared.contains_key(&key) {
            problems.push(json!({"file": key, "problem": "extra"}));
        }
    }
    let ok = problems.is_empty();
    println!(
        "{}",
        json!({"ok": ok, "files": declared.len(), "problems": problems,
               "manifest_sha256": manifest["manifest_sha256"],
               "peak_rss_kib": shipcore::peak_rss_kib()})
    );
    ok
}

fn verify_sig(manifest_path: &Path, sig_path: &Path) -> bool {
    let manifest = load_json(manifest_path);
    let record = load_json(sig_path);
    let hash = manifest_hash(&manifest);
    if hash != manifest["manifest_sha256"].as_str().unwrap_or("")
        || hash != record["manifest_sha256"].as_str().unwrap_or("")
    {
        println!("{}", json!({"ok": false, "error": "manifest hash does not match signature record"}));
        return false;
    }
    let pub_bytes = shipcore::unhex(record["public_key"].as_str().unwrap_or("")).unwrap_or_default();
    let sig_bytes = shipcore::unhex(record["signature"].as_str().unwrap_or("")).unwrap_or_default();
    let ok = UnparsedPublicKey::new(&ED25519, &pub_bytes)
        .verify(hash.as_bytes(), &sig_bytes)
        .is_ok();
    println!("{}", json!({"ok": ok, "manifest_sha256": hash, "public_key": record["public_key"]}));
    ok
}

fn arg_after(args: &[String], flag: &str) -> Option<String> {
    args.iter().position(|a| a == flag).and_then(|i| args.get(i + 1)).cloned()
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    match args.first().map(|s| s.as_str()) {
        Some("keygen") => {
            let prefix = arg_after(&args, "--out-prefix").unwrap_or_else(|| "pod-key".into());
            keygen(Path::new(&prefix));
        }
        Some("manifest") => {
            let dir = args.get(1).unwrap_or_else(|| fail("usage: pod manifest <dir> --title T -o out.json"));
            let title = arg_after(&args, "--title").unwrap_or_else(|| "Proof of Done".into());
            let out = arg_after(&args, "-o").unwrap_or_else(|| "pod-manifest.json".into());
            let manifest = build_manifest(Path::new(dir), &title);
            shipcore::atomic_write(
                Path::new(&out),
                serde_json::to_string_pretty(&manifest).unwrap().as_bytes(),
            )
            .unwrap();
            println!(
                "{}",
                json!({"ok": true, "manifest": out,
                       "files": manifest["files"].as_object().map(|o| o.len()).unwrap_or(0),
                       "manifest_sha256": manifest["manifest_sha256"],
                       "peak_rss_kib": shipcore::peak_rss_kib()})
            );
        }
        Some("sign") => {
            let manifest = arg_after(&args, "--manifest").unwrap_or_else(|| fail("--manifest required"));
            let key = arg_after(&args, "--key").unwrap_or_else(|| fail("--key required"));
            let out = arg_after(&args, "-o")
                .unwrap_or_else(|| format!("{manifest}.sig.json"));
            sign(Path::new(&manifest), Path::new(&key), Path::new(&out));
        }
        Some("verify") => {
            let dir = args.get(1).unwrap_or_else(|| fail("usage: pod verify <dir> --manifest m.json"));
            let manifest = arg_after(&args, "--manifest").unwrap_or_else(|| fail("--manifest required"));
            if !verify(Path::new(dir), Path::new(&manifest)) {
                std::process::exit(1);
            }
        }
        Some("verify-sig") => {
            let manifest = arg_after(&args, "--manifest").unwrap_or_else(|| fail("--manifest required"));
            let sig = arg_after(&args, "--sig").unwrap_or_else(|| fail("--sig required"));
            if !verify_sig(Path::new(&manifest), Path::new(&sig)) {
                std::process::exit(1);
            }
        }
        Some("--version") | Some("version") => println!("pod {}", env!("CARGO_PKG_VERSION")),
        _ => {
            eprintln!("Proof of Done by NeuGI.\nusage: pod keygen|manifest|sign|verify|verify-sig");
            std::process::exit(2);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn tempdir(tag: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("pod-test-{}-{}", tag, std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        dir
    }

    #[test]
    fn manifest_roundtrip_and_tamper() {
        let dir = tempdir("roundtrip");
        std::fs::write(dir.join("hasil é.txt"), "selesai").unwrap();
        std::fs::create_dir_all(dir.join("sub")).unwrap();
        std::fs::write(dir.join("sub/船.txt"), "done").unwrap();
        let manifest = build_manifest(&dir, "test");
        let mpath = dir.join("manifest.json");
        // Manifest lives outside the verified tree in real use; here
        // write it after building, then remove before verify.
        std::fs::write(&mpath, serde_json::to_string_pretty(&manifest).unwrap()).unwrap();
        let copy = std::env::temp_dir().join(format!("pod-manifest-{}.json", std::process::id()));
        std::fs::copy(&mpath, &copy).unwrap();
        std::fs::remove_file(&mpath).unwrap();
        assert!(verify(&dir, &copy));
        std::fs::write(dir.join("hasil é.txt"), "diubah").unwrap();
        assert!(!verify(&dir, &copy));
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[test]
    fn sign_and_verify_sig() {
        let dir = tempdir("sign");
        std::fs::write(dir.join("a.txt"), "alpha").unwrap();
        let manifest = build_manifest(&dir, "sign test");
        let mpath = std::env::temp_dir().join(format!("pod-sign-manifest-{}.json", std::process::id()));
        std::fs::write(&mpath, serde_json::to_string_pretty(&manifest).unwrap()).unwrap();
        let prefix = std::env::temp_dir().join(format!("pod-key-{}", std::process::id()));
        keygen(&prefix);
        let sig = std::env::temp_dir().join(format!("pod-sig-{}.json", std::process::id()));
        sign(&mpath, &prefix.with_extension("key"), &sig);
        assert!(verify_sig(&mpath, &sig));
        // Tampered manifest must fail signature verification.
        let mut bad = manifest.clone();
        bad["title"] = json!("palsu");
        std::fs::write(&mpath, serde_json::to_string_pretty(&bad).unwrap()).unwrap();
        assert!(!verify_sig(&mpath, &sig));
        let _ = std::fs::remove_dir_all(&dir);
    }
}
