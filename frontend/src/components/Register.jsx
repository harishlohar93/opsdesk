import { useState } from "react";
import { Headset, UserPlus, ArrowLeft } from "lucide-react";
import { register } from "../services/api";

function Register({ onBackToLogin, onRegistered }) {

  const [formData, setFormData] = useState({
    first_name: "",
    last_name: "",
    username: "",
    email: "",
    password: "",
    confirm_password: "",
  });

  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const inputClass =
    "w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-sm text-slate-100 outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20";

  function handleChange(event) {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));

    setErrors((previous) => ({
      ...previous,
      [name]: null,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setErrors({});

    if (formData.password !== formData.confirm_password) {
      setErrors({
        confirm_password: "Passwords do not match.",
      });

      return;
    }

    setLoading(true);

    try {
      await register(formData);

      onRegistered();

    } catch (err) {

      if (
        err.data &&
        typeof err.data === "object" &&
        !Array.isArray(err.data)
      ) {
        setErrors(err.data);
      } else {
        setErrors({
          detail: err.message,
        });
      }

    } finally {
      setLoading(false);
    }
  }

  function renderError(field) {
    if (!errors[field]) return null;

    return (
      <p className="mt-1 text-xs text-red-400">
        {Array.isArray(errors[field])
          ? errors[field].join(" ")
          : String(errors[field])}
      </p>
    );
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-950 p-4 text-slate-100">

      <div className="w-full max-w-lg rounded-2xl border border-slate-800 bg-slate-900 p-8 shadow-xl">

        <div className="mb-7 text-center">

          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-blue-600">
            <Headset size={30} />
          </div>

          <h1 className="text-2xl font-bold">
            Create your account
          </h1>

          <p className="mt-2 text-sm text-slate-400">
            Get started with OpsDesk
          </p>

        </div>

        {(errors.detail || errors.non_field_errors) && (
          <div className="mb-5 rounded-xl border border-red-900 bg-red-950 p-3 text-sm text-red-300">
            {renderError("detail")}
            {renderError("non_field_errors")}
          </div>
        )}

        <form
          onSubmit={handleSubmit}
          className="space-y-4"
        >

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">

            <div>
              <label className="mb-2 block text-sm font-medium">
                First Name
              </label>

              <input
                className={inputClass}
                name="first_name"
                placeholder="First name"
                value={formData.first_name}
                onChange={handleChange}
                autoComplete="given-name"
              />

              {renderError("first_name")}
            </div>

            <div>
              <label className="mb-2 block text-sm font-medium">
                Last Name
              </label>

              <input
                className={inputClass}
                name="last_name"
                placeholder="Last name"
                value={formData.last_name}
                onChange={handleChange}
                autoComplete="family-name"
              />

              {renderError("last_name")}
            </div>

          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">
              Username
            </label>

            <input
              className={inputClass}
              name="username"
              placeholder="Choose a username"
              value={formData.username}
              onChange={handleChange}
              autoComplete="username"
              required
            />

            {renderError("username")}
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">
              Email Address
            </label>

            <input
              className={inputClass}
              type="email"
              name="email"
              placeholder="you@example.com"
              value={formData.email}
              onChange={handleChange}
              autoComplete="email"
              required
            />

            {renderError("email")}
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">
              Password
            </label>

            <input
              className={inputClass}
              type="password"
              name="password"
              placeholder="Create a strong password"
              value={formData.password}
              onChange={handleChange}
              autoComplete="new-password"
              required
            />

            {renderError("password")}
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium">
              Confirm Password
            </label>

            <input
              className={inputClass}
              type="password"
              name="confirm_password"
              placeholder="Repeat your password"
              value={formData.confirm_password}
              onChange={handleChange}
              autoComplete="new-password"
              required
            />

            {renderError("confirm_password")}
          </div>

          <button
            type="submit"
            disabled={loading}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-blue-600 py-3 font-medium text-white transition hover:bg-blue-700 disabled:opacity-50"
          >
            <UserPlus size={18} />

            {loading ? "Creating account..." : "Create Account"}
          </button>

        </form>

        <div className="mt-6 border-t border-slate-800 pt-5 text-center">

          <p className="text-sm text-slate-400">
            Already have an account?
          </p>

          <button
            type="button"
            onClick={onBackToLogin}
            disabled={loading}
            className="mx-auto mt-2 flex items-center justify-center gap-2 text-sm font-medium text-blue-400 hover:text-blue-300 disabled:opacity-50"
          >
            <ArrowLeft size={16} />
            Back to Sign In
          </button>

        </div>

      </div>

    </div>
  );
}

export default Register;