#!/bin/bash
# =============================================================================
# Установка Chaos Mesh для chaos testing
# =============================================================================

set -e

echo "🔥 Установка Chaos Mesh..."

# Добавляем Helm репозиторий
helm repo add chaos-mesh https://charts.chaos-mesh.org
helm repo update

# Создаем namespace
kubectl create namespace chaos-mesh --dry-run=client -o yaml | kubectl apply -f -

# Устанавливаем Chaos Mesh
helm upgrade --install chaos-mesh chaos-mesh/chaos-mesh \
    --namespace chaos-mesh \
    --set dashboard.securityMode=false \
    --wait

echo ""
echo "✅ Chaos Mesh установлен!"
echo ""
echo "📊 Доступ к Dashboard:"
echo "  kubectl port-forward svc/chaos-dashboard -n chaos-mesh 2333:2333"
echo "  Откройте: http://localhost:2333"
echo ""
echo "📝 Применение экспериментов:"
echo "  kubectl apply -f manifests/chaos/chaos-mesh-experiments.yaml"
echo ""

