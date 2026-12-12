// Preferences page: e-mail change (2 steps) and password change, via AJAX.
(function ($) {
  var url = $("#edit-url").val();
  var token = $("input[name=csrfmiddlewaretoken]").first().val();
  var newEmail = "";

  function feedback($el, ok, text) {
    $el.removeClass("dl-alert-success dl-alert-danger").addClass(ok ? "dl-alert-success" : "dl-alert-danger").text(text || "");
  }

  $("#email-send").on("click", function () {
    newEmail = $("#new-email").val();
    $.post(url, { action: "changeemailfirst", email: newEmail, password: $("#email-password").val(), csrfmiddlewaretoken: token })
      .done(function (r) {
        if (r.success === "Vrai") { $("#email-step-1").addClass("d-none"); $("#email-step-2").removeClass("d-none"); feedback($("#email-feedback"), true, ""); }
        else feedback($("#email-feedback"), false, r.errorfirst);
      });
  });

  $("#email-confirm").on("click", function () {
    $.post(url, { action: "changemailsecond", code: $("#email-code").val(), csrfmiddlewaretoken: token })
      .done(function (r) {
        if (r.success === "Vrai") {
          $("#current-email").text(newEmail);
          $("#email-step-2").addClass("d-none"); $("#email-step-1").removeClass("d-none");
          $("#new-email, #email-password, #email-code").val("");
          feedback($("#email-feedback"), true, "Ton email a bien été changé.");
        } else feedback($("#email-feedback"), false, r.errorfirst);
      });
  });

  $("#pw-save").on("click", function () {
    $.post(url, {
      action: "changepassword", normalpassword: $("#pw-old").val(), newpassword: $("#pw-new").val(),
      cnewpassword: $("#pw-repeat").val(), csrfmiddlewaretoken: token
    }).done(function (r) {
      if (r.success === "Vrai") { $("#pw-old, #pw-new, #pw-repeat").val(""); feedback($("#pw-feedback"), true, "Ton mot de passe a été changé."); }
      else feedback($("#pw-feedback"), false, r.errorsecond);
    });
  });
})(jQuery);
