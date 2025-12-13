#!/bin/bash
# =============================================================================
# Полная установка ArgoCD и настройка приложений
# =============================================================================

set -e

echo "🚀 Полная настройка ArgoCD для team11"
echo "======================================="

# 1. Создаем namespace ArgoCD
echo ""
echo "📦 1/5 Создание namespace ArgoCD..."
kubectl apply -f namespace.yaml

# 2. Устанавливаем ArgoCD
echo ""
echo "📦 2/5 Установка ArgoCD..."
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# 3. Ждем готовности
echo ""
echo "⏳ 3/5 Ожидание готовности ArgoCD (до 5 минут)..."
kubectl wait --for=condition=available --timeout=300s deployment/argocd-server -n argocd
kubectl wait --for=condition=available --timeout=300s deployment/argocd-repo-server -n argocd
kubectl wait --for=condition=available --timeout=300s deployment/argocd-applicationset-controller -n argocd

# 4. Создаем проект и приложения
echo ""
echo "📦 4/5 Создание ArgoCD Project..."
kubectl apply -f ../projects/team11-project.yaml

# 5. Деплоим App of Apps
echo ""
echo "📦 5/5 Создание App of Apps (мастер-приложение)..."
kubectl apply -f ../app-of-apps.yaml

# Получаем пароль
echo ""
echo "✅ Установка завершена!"
echo ""
echo "======================================="
echo "📋 Данные для входа:"
echo "======================================="
echo ""
echo "Username: admin"
echo -n "Password: "
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
echo ""
echo ""
echo "======================================="
echo "🌐 Доступ к ArgoCD UI:"
echo "======================================="
echo ""
echo "Вариант 1 - Port Forward:"
echo "  kubectl port-forward svc/argocd-server -n argocd 8080:443"
echo "  Откройте: https://localhost:8080"
echo ""
echo "Вариант 2 - LoadBalancer (если поддерживается):"
echo "  kubectl patch svc argocd-server -n argocd -p '{\"spec\": {\"type\": \"LoadBalancer\"}}'"
echo ""
echo "Вариант 3 - NodePort:"
echo "  kubectl patch svc argocd-server -n argocd -p '{\"spec\": {\"type\": \"NodePort\"}}'"
echo ""
echo "======================================="
echo "📊 Статус приложений:"
echo "======================================="
kubectl get applications -n argocd 2>/dev/null || echo "Приложения ещё создаются..."
echo ""

