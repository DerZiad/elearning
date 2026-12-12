// Two-step sign-up form. Same flow as before:
//  step 1 -> client checks + AJAX "id=1" (is the e-mail free?)
//  step 2 -> client checks + AJAX "id=2" (is the username free?) -> final POST
//  the server answers with the "enter your code" page, which replaces this one.
(function ($) {
  var url = window.SIGNUP_URL;
  var token = $("input[name=csrfmiddlewaretoken]").val();
  var personne = {};
  var errors;

  function addError(field, message) { if (!errors[field]) errors[field] = message; }
  function showErrors() {
    $(".dl-error").text("");
    $.each(errors, function (field, message) { $("#" + field + "-error, #" + field).filter(".dl-error").text(message); });
  }
  function val(name) { return $.trim($("[name=" + name + "]").val() || ""); }

  function checkStep1(data) {
    if (data.prenom.length < 3 || data.prenom.length > 20) addError("prenom", "Le prénom doit contenir entre 3 et 20 caractères");
    if (data.nom.length < 3 || data.nom.length > 20) addError("nom", "Le nom doit contenir entre 3 et 20 caractères");
    if (!/^([a-zA-Z0-9_\-\.]+)@(([a-zA-Z0-9\-]+\.)+)([a-zA-Z]{2,5})$/.test(data.email)) addError("email", "Veuillez entrer un email valide");
    else if (data.email.length > 30) addError("email", "L'email doit contenir au plus 30 caractères");
    if (data.address.length < 10 || data.address.length > 40) addError("address", "L'adresse doit contenir entre 10 et 40 caractères");
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(data.birthday);
    if (!m) { addError("dateerror", "Choisis ta date de naissance"); return; }
    var year = +m[1];
    if (year < 1920 || year > new Date().getFullYear() - 5) addError("dateerror", "Cette date de naissance n'est pas valide");
    data.datedenaissance = (+m[3]) + "-" + (+m[2]) + "-" + year;  // D-M-YYYY, as the server expects
  }

  function checkStep2(data) {
    if (!data.username || data.username.length > 18) addError("username", "Le pseudo doit contenir entre 1 et 18 caractères");
    var p = data.password;
    if (p.length < 9 || p.length > 20) addError("password", "Le mot de passe doit contenir entre 9 et 20 caractères");
    else if ((p.match(/\d/g) || []).length < 4) addError("password", "Le mot de passe doit contenir au moins 4 chiffres");
    else if (!/[A-ZÀ-Ý]/.test(p)) addError("password", "Le mot de passe doit contenir au moins une majuscule");
    if (p !== data.cfpassword) addError("cfpassword", "La confirmation doit être identique");
  }

  function goTo(step) {
    $("#ja-ss").toggleClass("d-none", step !== 1);
    $("#Connector").toggleClass("d-none", step !== 2);
    $("#step-bar-2").toggleClass("is-active", step === 2);
    $("#signup-error").hide();
  }

  $("#Suivant").on("click", function () {
    errors = {};
    var data = { prenom: val("prenom"), nom: val("nom"), sexe: val("sexe"), birthday: val("birthday"), address: val("address"), email: val("email") };
    checkStep1(data);
    if (!$.isEmptyObject(errors)) return showErrors();
    $.post(url, { id: "1", email: data.email, csrfmiddlewaretoken: token }).done(function (response) {
      if (response.email) { addError("email", response.email); return showErrors(); }
      $.extend(personne, data);
      showErrors();
      goTo(2);
    });
  });

  $("#Precedent").on("click", function () { goTo(1); });

  $("#Inscription").on("click", function () {
    errors = {};
    var data = { username: val("username"), password: $("[name=password]").val(), cfpassword: $("[name=cfpassword]").val() };
    checkStep2(data);
    if (!$.isEmptyObject(errors)) return showErrors();
    var $btn = $(this).prop("disabled", true);
    $.post(url, { id: "2", username: data.username, csrfmiddlewaretoken: token }).done(function (response) {
      if (response.username) { $btn.prop("disabled", false); addError("username", response.username); return showErrors(); }
      $.post(url, {
        nom: personne.nom, prenom: personne.prenom, email: personne.email, datedenaissance: personne.datedenaissance,
        username: data.username, password: data.password, sexe: personne.sexe, address: personne.address,
        csrfmiddlewaretoken: token
      }).done(function (html) {
        if (html === "You re trying to hack") {
          $btn.prop("disabled", false);
          $("#signup-error").text("Certaines informations ne sont pas valides. Vérifie le formulaire.").show();
          return;
        }
        document.open(); document.write(html); document.close();
      }).fail(function () { $btn.prop("disabled", false); });
    }).fail(function () { $btn.prop("disabled", false); });
  });
})(jQuery);
