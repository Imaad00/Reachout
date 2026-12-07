"""Outbound safety: test sends can never reach a startup in the database."""


def check_test_recipient(addr, startups, test_mode):
    if test_mode is not True:
        raise PermissionError("test_mode must be true")
    addr = (addr or "").strip().lower()
    if "@" not in addr:
        raise ValueError("Enter a valid email address")
    dom = addr.rsplit("@", 1)[1]
    for s in startups:
        if dom == s["domain"] or dom.endswith("." + s["domain"]):
            raise PermissionError(
                f"{s['domain']} belongs to a startup in the database. Test sends go to your own address only."
            )
    return addr
