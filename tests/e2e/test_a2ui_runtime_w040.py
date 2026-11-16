"""Uji E2E Runtime Protokol A2UI v1.0: createSurface, updateComponents, updateDataModel, deleteSurface, @path, a2ui:action (W-040 / T25)."""

import pytest


@pytest.mark.e2e
def test_a2ui_runtime_lifecycle_binding_and_action(base_url, make_page):
    """Pastikan siklus pesan A2UI v1.0, two-way @path binding, dan event a2ui:action bekerja inkremental."""
    page = make_page(width=768, height=800)
    page.goto(f"{base_url}/v2/a2ui/gallery.html", wait_until="networkidle")
    page.add_script_tag(url=f"{base_url}/v2/a2ui/runtime.js")
    page.evaluate("""() => {
      const m = document.createElement("div");
      m.id = "mount";
      document.body.innerHTML = "";
      document.body.appendChild(m);
    }""")

    result = page.evaluate(
        """async () => {
          const mapping = await fetch("%s/v2/a2ui/mapping.json").then(r => r.json());
          const rt = window.DasaA2UIRuntime.createRuntime({ mapping });
          const mount = document.getElementById("mount");

          const events = [];
          mount.addEventListener("a2ui:action", e => events.push(e.detail));

          rt.processMessage({
            createSurface: {
              surfaceId: "s1",
              palette: "sky",
              root: "col",
              dataModel: { user: { name: "Budi" } },
              components: {
                col: { component: "Column", children: ["greet", "inp", "btn"] },
                greet: { component: "Text", text: { "@path": "/user/name" } },
                inp: { component: "TextField", label: "Nama", value: { "@path": "/user/name" }, variant: "shortText" },
                btn: { component: "Button", child: "btn_lbl", variant: "primary", action: { event: { name: "save", context: { nama: { "@path": "/user/name" } } } } },
                btn_lbl: { component: "Text", text: "Simpan" }
              }
            }
          }, mount);

          const inpEl = mount.querySelector("input");
          inpEl.focus();
          const initialText = mount.querySelector("p.text--body").textContent;

          // updateDataModel harus menjaga referensi DOM input (tidak render ulang penuh)
          rt.processMessage({ updateDataModel: { surfaceId: "s1", path: "/user/name", value: "Sari" } });
          const afterModelText = mount.querySelector("p.text--body").textContent;
          const sameInputRef = mount.querySelector("input") === inpEl;

          // Two-way binding dari input
          inpEl.value = "Radian";
          inpEl.dispatchEvent(new Event("input", { bubbles: true }));
          const afterInputText = mount.querySelector("p.text--body").textContent;

          // updateComponents
          rt.processMessage({
            updateComponents: {
              surfaceId: "s1",
              components: {
                col: { component: "Column", children: ["greet", "inp", "btn", "badge1"] },
                badge1: { component: "Badge", text: "Baru", variant: "success" }
              }
            }
          });
          const hasBadge = Boolean(mount.querySelector(".badge--success"));

          // Action dispatch
          mount.querySelector("button").click();

          // deleteSurface
          const surfaceCountBeforeDelete = Boolean(rt.getSurface("s1"));
          rt.processMessage({ deleteSurface: { surfaceId: "s1" } });
          const surfaceAfterDelete = rt.getSurface("s1");
          const emptyMount = mount.innerHTML === "";

          return {
            initialText,
            afterModelText,
            sameInputRef,
            afterInputText,
            hasBadge,
            events,
            surfaceCountBeforeDelete,
            surfaceAfterDelete,
            emptyMount
          };
        }"""
        % base_url
    )

    assert result["initialText"] == "Budi"
    assert result["afterModelText"] == "Sari"
    assert result["sameInputRef"] is True
    assert result["afterInputText"] == "Radian"
    assert result["hasBadge"] is True
    assert len(result["events"]) == 1
    assert result["events"][0]["surfaceId"] == "s1"
    assert result["events"][0]["context"]["nama"] == "Radian"
    assert result["surfaceCountBeforeDelete"] is True
    assert result["surfaceAfterDelete"] is None
    assert result["emptyMount"] is True
