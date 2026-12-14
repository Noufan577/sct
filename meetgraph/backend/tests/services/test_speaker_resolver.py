import pytest
from app.services.speaker_resolver import resolve_speakers


def _seg(id, speaker, text):
    return {"id": id, "speaker": speaker, "text": text}


@pytest.mark.asyncio
async def test_self_introduction_maps_label():
    segments = [
        _seg("s1", "Speaker 1", "Hi everyone, I'm Rahul."),
        _seg("s2", "Speaker 2", "Good morning."),
    ]
    out = await resolve_speakers(segments)
    assert out["Speaker 1"]["person"] == "Rahul"
    assert out["Speaker 1"]["method"] == "regex_self_intro"
    assert out["Speaker 1"]["evidence_segment_id"] == "s1"


@pytest.mark.asyncio
async def test_addressed_by_name_low_confidence():
    segments = [
        _seg("s1", "Speaker A", "Thanks, Arjun, for the update."),
        _seg("s2", "Speaker B", "Done."),
    ]
    out = await resolve_speakers(segments)
    # Speaker B is addressed; maps to Arjun with low confidence.
    assert out["Speaker B"]["person"] == "Arjun"
    assert out["Speaker B"]["confidence"] == 0.5
    assert out["Speaker B"]["method"] == "regex_addressed_by_name"


@pytest.mark.asyncio
async def test_unresolved_keeps_label():
    segments = [_seg("s1", "Speaker 9", "Hello there.")]
    out = await resolve_speakers(segments)
    assert out["Speaker 9"]["person"] == "Speaker 9"
    assert out["Speaker 9"]["method"] == "unresolved"
    assert out["Speaker 9"]["confidence"] == 0.0


@pytest.mark.asyncio
async def test_confirmed_reuse_wins():
    segments = [_seg("s1", "Speaker 1", "I'll take that task.")]
    out = await resolve_speakers(segments, prior_confirmed={"Speaker 1": "Meera"})
    assert out["Speaker 1"]["person"] == "Meera"
    assert out["Speaker 1"]["method"] == "confirmed_reuse"


@pytest.mark.asyncio
async def test_greetings_not_treated_as_names():
    segments = [_seg("s1", "Speaker 1", "Sure, sir. You're welcome.")]
    out = await resolve_speakers(segments)
    assert out["Speaker 1"]["method"] == "unresolved"
