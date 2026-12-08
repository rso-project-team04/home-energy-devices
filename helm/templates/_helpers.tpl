{{/*
Template helpers for the devices chart.

By default the Service name is the bare chart name ("devices"), NOT a
release-prefixed name, so sibling services (and the UI) can address it at a
stable DNS name. Set fullnameOverride to change it.
*/}}

{{- define "devices.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "devices.fullname" -}}
{{- default (include "devices.name" .) .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "devices.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{/* Common labels. Call with the root context ($). */}}
{{- define "devices.labels" -}}
helm.sh/chart: {{ include "devices.chart" . }}
app.kubernetes.io/part-of: delivery-app
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

{{/* Selector labels. Call with the root context ($). */}}
{{- define "devices.selectorLabels" -}}
app.kubernetes.io/name: {{ include "devices.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/component: devices
{{- end -}}

{{/* Host of the database: the in-cluster service unless database.host overrides it. */}}
{{- define "devices.dbHost" -}}
{{- if .Values.database.host -}}
{{- .Values.database.host -}}
{{- else -}}
{{- printf "%s-db" (include "devices.fullname" .) -}}
{{- end -}}
{{- end -}}

{{/* Name of the Secret holding DATABASE_URL (pre-created one in prod). */}}
{{- define "devices.dbSecret" -}}
{{- default (printf "%s-db" (include "devices.fullname" .)) .Values.database.existingSecret -}}
{{- end -}}
