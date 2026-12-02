;;; check_lsp_inlay_hints.el --- check a config shows LSP inlay hints  -*- lexical-binding: t -*-
;;
;; Loads an Emacs config's init.el, opens a source file, starts lsp-mode on it,
;; asks the language server for inlay hints over the whole buffer, and passes
;; when at least one `lsp-inlay-hint' overlay appears within the timeout.  It
;; also fails when the config leaves `lsp-inlay-hint-enable' off, since then
;; lsp-mode never turns hints on in a live session.
;;
;; Run headless (see check_lsp_inlay_hints.sh), in the project's container, so
;; the language server, the build directory and the pinned LSP root exist:
;;   emacs --batch --eval '(setq bill/test-emacs-d "<.emacs.d>" bill/test-file "<source>" bill/test-timeout 90)' \
;;         -l check_lsp_inlay_hints.el

(defvar bill/test-emacs-d)
(defvar bill/test-file)
(defvar bill/test-timeout)

(setq user-emacs-directory (file-name-as-directory bill/test-emacs-d))
(load (expand-file-name "init.el" user-emacs-directory) nil t)
(require 'lsp-mode)

(defun bill/test-fail (format-string &rest arguments)
  "Print FORMAT-STRING with ARGUMENTS on stderr and exit with status 1."
  (message "FAIL: %s" (apply #'format format-string arguments))
  (kill-emacs 1))

(unless lsp-inlay-hint-enable
  (bill/test-fail "lsp-inlay-hint-enable is nil after loading %sinit.el"
                  user-emacs-directory))

;; Keep lsp-mode's session file out of the config directory under test.
(setq lsp-session-file (make-temp-file "lsp-session-"))
(find-file bill/test-file)
(setq lsp-keep-workspace-alive nil)
(lsp)

(let ((deadline (+ (float-time) bill/test-timeout))
      (requested nil)
      (count 0))
  (while (and (zerop count) (< (float-time) deadline))
    (accept-process-output nil 1)
    (when (and (bound-and-true-p lsp--buffer-workspaces)
               (lsp-feature? "textDocument/inlayHint"))
      (unless requested
        (setq requested t))
      (lsp-update-inlay-hints (point-min) (point-max)))
    (setq count
          (seq-count (lambda (overlay) (overlay-get overlay 'lsp-inlay-hint))
                     (overlays-in (point-min) (point-max)))))
  (cond
   ((> count 0)
    (let ((first-hint
           (seq-find (lambda (overlay) (overlay-get overlay 'lsp-inlay-hint))
                     (overlays-in (point-min) (point-max)))))
      (message "PASS: %d inlay hints in %s (first: %S)" count bill/test-file
               (substring-no-properties (overlay-get first-hint 'before-string))))
    (kill-emacs 0))
   ((not requested)
    (bill/test-fail "no language server offering inlay hints attached to %s within %ss"
                    bill/test-file bill/test-timeout))
   (t
    (bill/test-fail "the server sent no inlay hints for %s within %ss"
                    bill/test-file bill/test-timeout))))
