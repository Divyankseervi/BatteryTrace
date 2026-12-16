(() => {
  const byId = id => document.getElementById(id);
  const status = byId("keyStatus");
  byId("workspaceKey").onclick = () => {
    status.textContent = "";
    byId("keyFile").value = "";
    byId("keyDialog").showModal();
  };
  byId("keyDownload").onclick = async () => {
    try {
      const {key} = await api("/api/workspace/key", {body:{}});
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([key], {type:"text/plain"}));
      a.download = "BatteryTrace-recovery.txt";
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 10000);
      status.textContent = "Keep the file private. It works after your first saved change.";
    } catch (e) { status.textContent = e.message; }
  };
  byId("keyRestore").onclick = async () => {
    try {
      const file = byId("keyFile").files[0];
      if (!file || file.size > 160) throw new Error("Choose your BatteryTrace recovery file.");
      const key = (await file.text()).trim();
      if (!/^[0-9]{10}-[a-f0-9]{32}\.[a-f0-9]{64}$/.test(key)) throw new Error("Invalid recovery file.");
      await api("/api/workspace/restore", {body:{key}});
      location.reload();
    } catch(e) { status.textContent = e.message; }
  };
})();
