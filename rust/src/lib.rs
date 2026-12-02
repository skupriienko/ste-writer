#![forbid(unsafe_code)]

const AUXILIARIES: &[&str] = &["is", "are", "was", "were", "be", "been", "being"];

const NON_PARTICIPLES: &[&str] = &[
    "speed", "need", "seed", "bleed", "feed", "weed", "breed", "steed",
    "even", "open", "often", "seven", "ten", "chicken", "kitchen",
    "sudden", "frozen", "wooden", "golden",
];

const SINGLE_FLUFF_WORDS: &[&str] = &[
    "delve", "testament", "tapestry", "crucial", "beacon", "seamless",
    "elevate", "multifaceted", "robust", "pivotal", "navigating",
    "foster", "holistic", "synergy", "unlock", "landscape", "revolutionize",
];

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct OversizedItem {
    pub sentence_index: usize,
    pub words: usize,
    pub text: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct PassiveItem {
    pub sentence_index: usize,
    pub text: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct FluffItem {
    pub sentence_index: usize,
    pub markers: Vec<String>,
    pub text: String,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SemicolonItem {
    pub sentence_index: usize,
    pub text: String,
}

#[derive(Debug, Clone, PartialEq)]
pub struct AuditResult {
    pub total_sentences: usize,
    pub oversized_sentences_count: usize,
    pub passive_voice_count: usize,
    pub ai_fluff_count: usize,
    pub semicolon_count: usize,
    pub ste_compliance_score: f64,
    pub oversized: Vec<OversizedItem>,
    pub passives: Vec<PassiveItem>,
    pub ai_fluff: Vec<FluffItem>,
    pub semicolons: Vec<SemicolonItem>,
}

fn strip_frontmatter(text: &str) -> &str {
    if !text.starts_with("---") {
        return text;
    }
    let after_first = &text[3..];
    let mut i = 0;
    let bytes = after_first.as_bytes();
    while i < bytes.len() && (bytes[i] == b' ' || bytes[i] == b'\t' || bytes[i] == b'\r') {
        i += 1;
    }
    if i >= bytes.len() || bytes[i] != b'\n' {
        return text;
    }
    let body_start = 3 + i + 1;
    let rest = &text[body_start..];
    let mut offset = 0usize;
    for line in rest.split_inclusive('\n') {
        let trimmed = line.trim_end_matches(['\r', '\n']).trim();
        if trimmed == "---" {
            return &rest[offset + line.len()..];
        }
        offset += line.len();
    }
    text
}

fn strip_list_prefix(trimmed: &str) -> &str {
    let bytes = trimmed.as_bytes();
    if bytes.len() >= 2 && (bytes[0] == b'*' || bytes[0] == b'-') && bytes[1].is_ascii_whitespace() {
        return trimmed[1..].trim_start();
    }
    let mut i = 0;
    while i < bytes.len() && bytes[i].is_ascii_digit() {
        i += 1;
    }
    if i > 0 && i + 1 < bytes.len() && bytes[i] == b'.' && bytes[i + 1].is_ascii_whitespace() {
        return trimmed[i + 1..].trim_start();
    }
    trimmed
}

pub fn split_sentences(text: &str) -> Vec<String> {
    let stripped = strip_frontmatter(text);
    let mut content = String::with_capacity(stripped.len());
    let mut in_code = false;

    for line in stripped.lines() {
        let trimmed = line.trim();
        if trimmed.starts_with("```") {
            in_code = !in_code;
            continue;
        }
        if in_code || trimmed.starts_with('#') || trimmed.starts_with("---") {
            continue;
        }
        let cleaned = strip_list_prefix(trimmed);
        if !cleaned.is_empty() {
            if !content.is_empty() {
                content.push(' ');
            }
            content.push_str(cleaned);
        }
    }

    let mut sentences = Vec::new();
    let bytes = content.as_bytes();
    let mut start = 0usize;
    let mut i = 0usize;
    while i < bytes.len() {
        if matches!(bytes[i], b'.' | b'!' | b'?') && i + 1 < bytes.len() && bytes[i + 1].is_ascii_whitespace() {
            let seg = content[start..=i].trim();
            if !seg.is_empty() {
                sentences.push(seg.to_string());
            }
            let mut next = i + 1;
            while next < bytes.len() && bytes[next].is_ascii_whitespace() {
                next += 1;
            }
            start = next;
            i = next;
            continue;
        }
        i += 1;
    }
    if start < bytes.len() {
        let tail = content[start..].trim();
        if !tail.is_empty() {
            sentences.push(tail.to_string());
        }
    }
    sentences
}

fn preview(s: &str) -> String {
    let p: String = s.chars().take(80).collect();
    format!("{p}...")
}

fn has_passive_voice(sentence: &str) -> bool {
    let lower = sentence.to_ascii_lowercase();
    let words: Vec<&str> = lower
        .split(|c: char| !c.is_ascii_alphanumeric())
        .filter(|w| !w.is_empty())
        .collect();
    for pair in words.windows(2) {
        if AUXILIARIES.contains(&pair[0]) {
            let part = pair[1];
            if (part.ends_with("ed") || part.ends_with("en"))
                && part.len() > 2
                && !NON_PARTICIPLES.contains(&part)
            {
                return true;
            }
        }
    }
    false
}

fn is_word_boundary_byte(b: Option<u8>) -> bool {
    match b {
        None => true,
        Some(c) => !(c.is_ascii_alphanumeric() || c == b'_'),
    }
}

fn find_fluff_markers(sentence: &str) -> Vec<String> {
    let lower = sentence.to_ascii_lowercase();
    let bytes = lower.as_bytes();
    let mut found = Vec::new();

    for &marker in SINGLE_FLUFF_WORDS
        .iter()
        .chain(["in conclusion", "dive into", "game-changer"].iter())
    {
        let mbytes = marker.as_bytes();
        let mut idx = 0usize;
        while idx + mbytes.len() <= bytes.len() {
            if &bytes[idx..idx + mbytes.len()] == mbytes {
                let left = if idx == 0 { None } else { Some(bytes[idx - 1]) };
                let right = if idx + mbytes.len() >= bytes.len() {
                    None
                } else {
                    Some(bytes[idx + mbytes.len()])
                };
                if is_word_boundary_byte(left) && is_word_boundary_byte(right) {
                    found.push(sentence[idx..idx + mbytes.len()].to_string());
                }
            }
            idx += 1;
        }
    }
    found.sort();
    found.dedup();
    found
}

pub fn audit_text(text: &str, max_words: usize) -> AuditResult {
    let sentences = split_sentences(text);
    let mut oversized = Vec::new();
    let mut passives = Vec::new();
    let mut ai_fluff = Vec::new();
    let mut semicolons = Vec::new();

    for (i, s) in sentences.iter().enumerate() {
        let idx = i + 1;
        let words = s.split_whitespace().count();
        if words > max_words {
            oversized.push(OversizedItem {
                sentence_index: idx,
                words,
                text: preview(s),
            });
        }
        if has_passive_voice(s) {
            passives.push(PassiveItem {
                sentence_index: idx,
                text: preview(s),
            });
        }
        let markers = find_fluff_markers(s);
        if !markers.is_empty() {
            ai_fluff.push(FluffItem {
                sentence_index: idx,
                markers,
                text: preview(s),
            });
        }
        if s.contains(';') {
            semicolons.push(SemicolonItem {
                sentence_index: idx,
                text: preview(s),
            });
        }
    }

    let total = sentences.len();
    let mut score = 100.0_f64;
    if total > 0 {
        let penalty = (oversized.len() * 3 + passives.len() * 2 + ai_fluff.len() * 4 + semicolons.len() * 2) as f64
            / (total as f64)
            * 20.0;
        score = (100.0 - penalty).clamp(0.0, 100.0);
        score = (score * 10.0).round() / 10.0;
    }

    AuditResult {
        total_sentences: total,
        oversized_sentences_count: oversized.len(),
        passive_voice_count: passives.len(),
        ai_fluff_count: ai_fluff.len(),
        semicolon_count: semicolons.len(),
        ste_compliance_score: score,
        oversized,
        passives,
        ai_fluff,
        semicolons,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn strips_frontmatter_and_code() {
        let doc = "---\ntitle: Demo\n---\n# H1\n```rust\nlet x = 1;\n```\nRun tests. Check logs.\n";
        let s = split_sentences(doc);
        assert_eq!(s, vec!["Run tests.", "Check logs."]);
    }

    #[test]
    fn detects_semicolons_and_passive_and_fluff() {
        let text = "The service was restarted; it is a robust tapestry.";
        let res = audit_text(text, 25);
        assert_eq!(res.total_sentences, 1);
        assert_eq!(res.semicolon_count, 1);
        assert_eq!(res.passive_voice_count, 1);
        assert_eq!(res.ai_fluff_count, 1);
        assert!(res.ste_compliance_score < 100.0);
    }

    #[test]
    fn filters_non_participles() {
        let res = audit_text("The door is open. The floor is wooden.", 25);
        assert_eq!(res.passive_voice_count, 0);
        assert_eq!(res.ste_compliance_score, 100.0);
    }

    #[test]
    fn handles_empty_input() {
        let res = audit_text("", 25);
        assert_eq!(res.total_sentences, 0);
        assert_eq!(res.ste_compliance_score, 100.0);
    }
}
