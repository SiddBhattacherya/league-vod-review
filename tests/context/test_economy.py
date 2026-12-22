from vodreview.context.economy import gold_spikes


def test_enemy_gold_spikes(game2):
    spikes = gold_spikes(*game2, team=100)  # Garen is red (200), so the enemy is blue
    assert [(s["champion"], s["from"], s["to"]) for s in spikes] == [
        ("MasterYi", "21:00", "24:00"), ("MasterYi", "25:00", "27:00"),
        ("MasterYi", "39:00", "41:00"), ("Caitlyn", "44:00", "45:51")]  # the last frame is the game's end
    # 25-27: no kills at all, the gold came from his solo bot tower and farm
    assert spikes[1]["kills"] == [] and spikes[1]["structures"] == ["bot inner tower"]
    assert "top inner tower" in spikes[2]["structures"]
