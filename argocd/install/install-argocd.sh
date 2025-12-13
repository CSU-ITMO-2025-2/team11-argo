#!/bin/bash
# =============================================================================
# Скрипт установки ArgoCD в кластер
# =============================================================================

set -e

echo "🚀 Установка ArgoCD..."

# Создаем namespace
kubectl apply -f namespace.yaml

# Устанавливаем ArgoCD (stable version)
echo "📦 Установка ArgoCD манифестов..."
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Ждем готовности подов
echo "⏳ Ожидание готовности ArgoCD..."
kubectl wait --for=condition=available --timeout=300s deployment/argocd-server -n argocd

# Получаем начальный пароль
echo ""
echo "✅ ArgoCD установлен!"
echo ""
echo "📋 Начальный пароль admin:"
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
echo ""
echo ""
echo "🌐 Для доступа к UI выполните:"
echo "   kubectl port-forward svc/argocd-server -n argocd 8080:443"
echo "   Откройте: https://localhost:8080"
echo ""
echo "🔧 Или через Ingress/LoadBalancer - настройте argocd-server service"

