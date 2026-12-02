#![forbid(unsafe_code)]

use std::env;
use std::io::{self, Read, Write};

use ste_writer_rs::audit_text;

fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 8);
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out
}

fn handle_request(payload: &str) -> String {
    let Some(rest) = payload.strip_prefix("AUDIT\n") else {
        return "{\"ok\":false,\"error\":\"Invalid command\"}".to_string();
    };
    let Some((max_words_str, text)) = rest.split_once('\n') else {
        return "{\"ok\":false,\"error\":\"Malformed AUDIT payload\"}".to_string();
    };
    let max_words: usize = max_words_str.trim().parse().unwrap_or(25);
    let r = audit_text(text, max_words);

    let mut out = format!(
        "{{\"ok\":true,\"total_sentences\":{},\"oversized_sentences_count\":{},\"passive_voice_count\":{},\"ai_fluff_count\":{},\"semicolon_count\":{},\"ste_compliance_score\":{:.1},\"oversized\":[",
        r.total_sentences,
        r.oversized_sentences_count,
        r.passive_voice_count,
        r.ai_fluff_count,
        r.semicolon_count,
        r.ste_compliance_score
    );
    for (i, item) in r.oversized.iter().enumerate() {
        if i > 0 {
            out.push(',');
        }
        out.push_str(&format!(
            "{{\"sentence_index\":{},\"words\":{},\"text\":\"{}\"}}",
            item.sentence_index,
            item.words,
            json_escape(&item.text)
        ));
    }
    out.push_str("],\"passives\":[");
    for (i, item) in r.passives.iter().enumerate() {
        if i > 0 {
            out.push(',');
        }
        out.push_str(&format!(
            "{{\"sentence_index\":{},\"text\":\"{}\"}}",
            item.sentence_index,
            json_escape(&item.text)
        ));
    }
    out.push_str("],\"ai_fluff\":[");
    for (i, item) in r.ai_fluff.iter().enumerate() {
        if i > 0 {
            out.push(',');
        }
        out.push_str(&format!("{{\"sentence_index\":{},\"markers\":[", item.sentence_index));
        for (j, m) in item.markers.iter().enumerate() {
            if j > 0 {
                out.push(',');
            }
            out.push('"');
            out.push_str(&json_escape(m));
            out.push('"');
        }
        out.push_str(&format!("],\"text\":\"{}\"}}", json_escape(&item.text)));
    }
    out.push_str("],\"semicolons\":[");
    for (i, item) in r.semicolons.iter().enumerate() {
        if i > 0 {
            out.push(',');
        }
        out.push_str(&format!(
            "{{\"sentence_index\":{},\"text\":\"{}\"}}",
            item.sentence_index,
            json_escape(&item.text)
        ));
    }
    out.push_str("]}");
    out
}

fn run_worker() -> io::Result<()> {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut reader = io::BufReader::new(stdin.lock());
    let mut writer = io::BufWriter::new(stdout.lock());

    loop {
        let mut len_buf = [0u8; 4];
        match reader.read_exact(&mut len_buf) {
            Ok(()) => {}
            Err(e) if e.kind() == io::ErrorKind::UnexpectedEof => break,
            Err(e) => return Err(e),
        }
        let len = u32::from_be_bytes(len_buf) as usize;
        if len > 32 * 1024 * 1024 {
            let err_msg = b"{\"ok\":false,\"error\":\"Payload too large\"}";
            writer.write_all(&(err_msg.len() as u32).to_be_bytes())?;
            writer.write_all(err_msg)?;
            writer.flush()?;
            continue;
        }
        let mut buf = vec![0u8; len];
        reader.read_exact(&mut buf)?;
        let payload = String::from_utf8_lossy(&buf);
        let resp = handle_request(&payload);
        let resp_bytes = resp.as_bytes();
        writer.write_all(&(resp_bytes.len() as u32).to_be_bytes())?;
        writer.write_all(resp_bytes)?;
        writer.flush()?;
    }
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--version") {
        println!("ste-writer-rs {}", env!("CARGO_PKG_VERSION"));
        return;
    }
    if args.iter().any(|a| a == "--worker") {
        if let Err(e) = run_worker() {
            eprintln!("worker error: {e}");
            std::process::exit(1);
        }
        return;
    }
    eprintln!("Usage: ste-writer-rs [--version | --worker]");
    std::process::exit(2);
}
