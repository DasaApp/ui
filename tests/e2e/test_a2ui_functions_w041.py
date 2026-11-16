"""Uji E2E Evaluator 14 Fungsi Standar & Validasi Client-Side A2UI v1.0 (W-041 / T26)."""

import pytest


@pytest.mark.e2e
def test_a2ui_14_functions_and_form_validation(base_url, make_page):
    """Pastikan 14 fungsi standar A2UI v1.0 bekerja dan validasi checks menampilkan/menghapus .field--error."""
    page = make_page(width=768, height=800)
    page.goto(f"{base_url}/v2/a2ui/gallery.html", wait_until="networkidle")
    page.add_script_tag(url=f"{base_url}/v2/a2ui/runtime.js")
    page.add_script_tag(url=f"{base_url}/v2/a2ui/functions.js")

    res = page.evaluate(
        """async () => {
          const F = window.DasaA2UIFunctions;
          const dm = { user: { nama: "Sari", total: 150000, tgl: "2026-11-16" } };

          const fnResults = {
            count: F.FUNCTIONS.length,
            requiredEmpty: F.evaluate({ "@call": "required", args: { value: "  " } }, dm),
            requiredOk: F.evaluate({ "@call": "required", args: { value: "Ada" } }, dm),
            regexOk: F.evaluate({ "@call": "regex", args: { value: "ABC-12", pattern: "^[A-Z]+-\\\\d+$" } }, dm),
            lengthFail: F.evaluate({ "@call": "length", args: { value: "ab", min: 3, max: 5 } }, dm),
            numericOk: F.evaluate({ "@call": "numeric", args: { value: "42", min: 10, max: 50 } }, dm),
            emailOk: F.evaluate({ "@call": "email", args: { value: "tim@dasa.id" } }, dm),
            emailBad: F.evaluate({ "@call": "email", args: { value: "bukan-email" } }, dm),
            formatString: F.evaluate({ "@call": "formatString", args: { value: "Halo ${/user/nama}!" } }, dm),
            formatNumber: F.evaluate({ "@call": "formatNumber", args: { value: 1234.5, decimals: 1, locale: "id-ID" } }, dm),
            formatCurrency: F.evaluate({ "@call": "formatCurrency", args: { value: { "@path": "/user/total" }, currency: "IDR", locale: "id-ID" } }, dm),
            formatDate: F.evaluate({ "@call": "formatDate", args: { value: "2026-11-16", format: "medium", locale: "id-ID" } }, dm),
            pluralZero: F.evaluate({ "@call": "pluralize", args: { value: 0, zero: "Kosong", one: "Satu", other: "Banyak" } }, dm),
            andOk: F.evaluate({ "@call": "and", args: { values: [true, { "@call": "required", args: { value: "x" } }] } }, dm),
            orOk: F.evaluate({ "@call": "or", args: { values: [false, true] } }, dm),
            notOk: F.evaluate({ "@call": "not", args: { value: false } }, dm),
            openUrlBlocked: F.evaluate({ "@call": "openUrl", args: { url: "javascript:alert(1)" } }, dm)
          };

          const mapping = await fetch("%s/v2/a2ui/mapping.json").then(r => r.json());
          const mount = document.createElement("div");
          document.body.innerHTML = "";
          document.body.appendChild(mount);

          const rt = window.DasaA2UIRuntime.createRuntime({ mapping });
          rt.processMessage({
            createSurface: {
              surfaceId: "val-form",
              root: "tf_email",
              dataModel: { email: "salah" },
              components: {
                tf_email: {
                  component: "TextField",
                  label: "Email",
                  value: { "@path": "/email" },
                  variant: "shortText",
                  checks: [
                    { condition: { "@call": "email", args: { value: { "@path": "/email" } } }, message: "Format email tidak valid." }
                  ]
                }
              }
            }
          }, mount);

          const fieldEl = mount.querySelector(".field");
          const errBefore = mount.querySelector(".field__error")?.textContent || "";
          const hasErrClassBefore = fieldEl.classList.contains("field--error");

          const inp = mount.querySelector("input");
          inp.value = "valid@dasa.id";
          inp.dispatchEvent(new Event("input", { bubbles: true }));

          const errAfter = mount.querySelector(".field__error");
          const hasErrClassAfter = fieldEl.classList.contains("field--error");

          return { fnResults, errBefore, hasErrClassBefore, errAfter: Boolean(errAfter), hasErrClassAfter };
        }"""
        % base_url
    )

    fn = res["fnResults"]
    assert fn["count"] == 14
    assert fn["requiredEmpty"] is False
    assert fn["requiredOk"] is True
    assert fn["regexOk"] is True
    assert fn["lengthFail"] is False
    assert fn["numericOk"] is True
    assert fn["emailOk"] is True
    assert fn["emailBad"] is False
    assert fn["formatString"] == "Halo Sari!"
    assert "1.234" in fn["formatNumber"]
    assert "Rp" in fn["formatCurrency"]
    assert "2026" in fn["formatDate"]
    assert fn["pluralZero"] == "Kosong"
    assert fn["andOk"] is True
    assert fn["orOk"] is True
    assert fn["notOk"] is True
    assert fn["openUrlBlocked"] is False

    assert res["hasErrClassBefore"] is True
    assert res["errBefore"] == "Format email tidak valid."
    assert res["hasErrClassAfter"] is False
    assert res["errAfter"] is False
