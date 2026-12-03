from api.text import detect_language, fold, tokenize


def test_fold_removes_accents_and_lowercases():
    assert fold("Señal ÓPTICA") == "senal optica"


def test_spanish_inflections_share_a_token():
    assert tokenize("reinicia", "es") == tokenize("reinicio", "es")
    assert tokenize("canales", "es") == tokenize("canal", "es")


def test_english_inflections_share_a_token():
    assert tokenize("channels", "en") == tokenize("channel", "en")


def test_stopwords_are_dropped_in_each_language():
    assert tokenize("el router de la casa", "es") == tokenize("router casa", "es")
    assert tokenize("what is the router", "en") == tokenize("router", "en")


def test_ip_addresses_stay_in_one_token():
    assert "169.254" in tokenize("una IP 169.254 sin DHCP", "es")
    assert "8.8.8.8" in tokenize("ping 8.8.8.8", "en")


def test_all_caps_acronyms_are_not_treated_as_stopwords():
    assert "los" in tokenize("la luz LOS está encendida", "es")
    assert "los" not in tokenize("revisa los cables", "es")


def test_detect_language():
    assert detect_language("¿Cómo reinicio el router?") == "es"
    assert detect_language("How do I reboot the router?") == "en"
