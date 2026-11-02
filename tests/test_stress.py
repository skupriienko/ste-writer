import time

from ste_writer.linter import audit_text


def test_stress_ste_writer():
    # 5,000 sentences with mixed AI fluff and passive constructions
    corpus = []
    for i in range(5000):
        if i % 3 == 0:
            corpus.append(
                "This is a testament to the robust and seamless tapestry of modern cloud computing."
            )
        elif i % 3 == 1:
            corpus.append("The server was restarted by the automated script.")
        else:
            corpus.append("Install the package with pip and run the test suite.")

    text = " ".join(corpus)

    t0 = time.perf_counter()
    res = audit_text(text)
    duration = time.perf_counter() - t0

    assert res["total_sentences"] == 5000
    assert res["ai_fluff_count"] > 1600
    assert res["passive_voice_count"] > 1600
    assert duration < 0.5, f"Linting 5,000 sentences took {duration}s (expected <0.5s)"
