// Small UI helpers shared by every page.
(function () {
  // Umlaut keyboard: <div class="dl-umlauts" data-target="fieldId"></div>
  // renders buttons that insert ä ö ü ß (and capitals) at the cursor.
  var letters = ["ä", "ö", "ü", "ß", "Ä", "Ö", "Ü"];
  document.querySelectorAll(".dl-umlauts").forEach(function (bar) {
    var field = document.getElementById(bar.dataset.target);
    if (!field) return;
    letters.forEach(function (letter) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "btn btn-ghost btn-sm";
      b.textContent = letter;
      b.addEventListener("click", function () {
        var start = field.selectionStart, end = field.selectionEnd;
        field.value = field.value.slice(0, start) + letter + field.value.slice(end);
        field.focus();
        field.selectionStart = field.selectionEnd = start + 1;
        field.dispatchEvent(new Event("input"));
      });
      bar.appendChild(b);
    });
  });

  // Live character counters: <small data-count-for="fieldId"></small>
  document.querySelectorAll("[data-count-for]").forEach(function (counter) {
    var field = document.getElementById(counter.dataset.countFor);
    if (!field) return;
    var update = function () {
      var words = field.value.trim() ? field.value.trim().split(/\s+/).length : 0;
      counter.textContent = field.value.length + " caractères · " + words + " mots";
    };
    field.addEventListener("input", update);
    update();
  });
})();
