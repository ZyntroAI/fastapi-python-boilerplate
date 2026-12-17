{{- define "skipPayment.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "skipPayment.fullname" -}}
{{- $name := include "skipPayment.name" . -}}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "skipPayment.labels" -}}
app.kubernetes.io/name: {{ include "skipPayment.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

{{- define "skipPayment.secretName" -}}
{{- $globalSecrets := (((.Values.global).secrets) | default dict) -}}
{{- if $globalSecrets.existingSecretName -}}
{{- $globalSecrets.existingSecretName -}}
{{- else -}}
{{- printf "%s-secrets" (include "skipPayment.fullname" .) -}}
{{- end -}}
{{- end -}}
