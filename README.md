# Team11 ArgoCD GitOps Repository

[![Build llamator-mcp](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/build-llamator-mcp.yml/badge.svg)](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/build-llamator-mcp.yml)
[![Build helm-service](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/build-helm-service.yml/badge.svg)](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/build-helm-service.yml)
[![Build api-gateway](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/build-api-gateway.yml/badge.svg)](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/build-api-gateway.yml)
[![Validate Manifests](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/validate-manifests.yml/badge.svg)](https://github.com/CSU-ITMO-2025-2/team11-argo/actions/workflows/validate-manifests.yml)

## 📖 Обзор

Этот репозиторий содержит:
- **CI/CD пайплайны** (GitHub Actions) для сборки Docker-образов
- **Kubernetes манифесты** для всех микросервисов
- **ArgoCD конфигурация** для GitOps-деплоя
- **Chaos Testing** окружение для тестирования устойчивости

## 🏗️ Структура проекта

```
team11-argo/
├── .github/workflows/           # GitHub Actions CI/CD
│   ├── build-llamator-mcp.yml   # CI для llamator-mcp
│   ├── build-helm-service.yml   # CI для helm-service
│   ├── build-api-gateway.yml    # CI для api-gateway
│   ├── validate-manifests.yml   # Валидация K8s манифестов
│   ├── deploy-chaos.yml         # Деплой chaos окружения
│   └── build-service-template.yml # Шаблон для новых сервисов
├── argocd/                      # ArgoCD конфигурация
│   ├── install/                 # Скрипты установки ArgoCD
│   ├── projects/                # ArgoCD Projects
│   ├── apps/                    # ArgoCD Applications
│   ├── applicationset.yaml      # ApplicationSet для авто-генерации
│   └── app-of-apps.yaml         # Мастер-приложение
├── manifests/                   # Kubernetes манифесты
│   ├── llamator-mcp/            # Манифесты llamator-mcp
│   ├── helm-service/            # Манифесты helm-service
│   ├── api-gateway/             # Манифесты api-gateway
│   └── chaos/                   # Chaos testing окружение
├── services/                    # Исходный код сервисов
│   ├── llamator-mcp/            # Llamator MCP сервис
│   ├── helm-service/            # Helm сервис
│   └── api-gateway/             # API Gateway
├── .kube-linter.yaml            # Конфиг kube-linter
└── .yamllint.yaml               # Конфиг yamllint
```

## 🚀 Быстрый старт

### 1. Установка ArgoCD

```bash
cd argocd/install
chmod +x setup-all.sh
./setup-all.sh
```

Или вручную:

```bash
# Создаем namespace
kubectl create namespace argocd

# Устанавливаем ArgoCD
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Получаем пароль
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
```

### 2. Доступ к ArgoCD UI

```bash
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

Откройте: https://localhost:8080
- **Username:** admin
- **Password:** (из команды выше)

### 3. Деплой приложений

```bash
# Создаем проект
kubectl apply -f argocd/projects/team11-project.yaml

# Деплоим App of Apps (создаст все приложения)
kubectl apply -f argocd/app-of-apps.yaml
```

## 🔄 CI/CD Pipeline

### Workflow при пуше в main:

```
Git Push → GitHub Actions → Build Docker Image → Push to GHCR → Update Image Tag → ArgoCD Sync → Deploy to Cluster
```

### Что происходит:
1. **Тесты** - запускаются unit-тесты (pytest)
2. **Сборка** - Docker образ собирается с Buildx
3. **Push** - образ пушится в GitHub Container Registry (ghcr.io)
4. **Обновление тега** - CI обновляет тег в values.yaml
5. **ArgoCD** - автоматически видит изменение и деплоит

### Ручной запуск:

Все workflows поддерживают `workflow_dispatch` - можно запустить вручную через GitHub UI.

## 📦 Сервисы

| Сервис | Описание | Порт |
|--------|----------|------|
| llamator-mcp | MCP сервис для Llamator | 8080 |
| helm-service | Управление Helm чартами | 8080 |
| api-gateway | API Gateway | 80 |

## 🔥 Chaos Testing

### Установка Chaos Mesh

```bash
cd argocd/install
chmod +x install-chaos-mesh.sh
./install-chaos-mesh.sh
```

### Запуск экспериментов

```bash
# Деплой chaos окружения через ArgoCD
kubectl apply -f argocd/apps/chaos-environment/application.yaml

# Или через GitHub Actions - workflow_dispatch
```

### Доступные эксперименты:
- **Network Delay** - задержка сети 100ms ± 50ms
- **Pod Kill** - случайное убийство подов
- **CPU Stress** - нагрузка CPU 80%
- **HTTP Fault** - отказ 10% HTTP запросов

## 🛡️ Валидация манифестов

Каждый PR/push проверяется:
- **kubeval** - структура Kubernetes манифестов
- **kube-linter** - лучшие практики безопасности
- **helm lint** - валидация Helm чартов
- **yamllint** - синтаксис YAML

## 🔧 Добавление нового сервиса

1. **Скопируйте шаблон CI:**
```bash
cp .github/workflows/build-service-template.yml .github/workflows/build-new-service.yml
```

2. **Замените переменные:**
   - `SERVICE_NAME` → имя сервиса
   - `SERVICE_PATH` → путь к Dockerfile

3. **Создайте манифесты:**
```bash
mkdir -p manifests/new-service
# Скопируйте и адаптируйте из manifests/llamator-mcp/
```

4. **Создайте ArgoCD Application:**
```bash
mkdir -p argocd/apps/new-service
# Скопируйте и адаптируйте из argocd/apps/llamator-mcp/
```

## 🌍 Environments

| Environment | Namespace | Описание |
|-------------|-----------|----------|
| Production | team11-prod | Основное окружение |
| Staging | team11-staging | Тестирование перед prod |
| Development | team11-dev | Разработка |
| Chaos | team11-chaos | Chaos testing |

## 🔐 Secrets

Необходимые GitHub Secrets:

| Secret | Описание |
|--------|----------|
| `GITHUB_TOKEN` | Автоматически доступен |
| `ARGOCD_AUTH_TOKEN` | (опционально) Для прямого sync |
| `ARGOCD_SERVER` | (опционально) URL ArgoCD сервера |
| `KUBECONFIG` | (опционально) Для chaos экспериментов |

## 📚 Полезные ссылки

- [ArgoCD Documentation](https://argo-cd.readthedocs.io/)
- [Chaos Mesh](https://chaos-mesh.org/)
- [Kustomize](https://kustomize.io/)
- [GitHub Actions](https://docs.github.com/en/actions)

## 📊 Связанные репозитории

- [team11-llamator-mcp](https://github.com/CSU-ITMO-2025-2/team11-llamator-mcp.git)
- [team11-helm](https://github.com/CSU-ITMO-2025-2/team11-helm.git)

---

Made with ❤️ by Team11

