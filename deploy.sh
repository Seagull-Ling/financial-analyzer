#!/bin/bash

# 财务报表分析系统部署脚本
# 支持本地部署和Docker部署

set -e

echo "🚀 财务报表分析系统部署脚本"
echo "================================"

# 检查命令是否存在
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 本地部署
deploy_local() {
    echo "📦 开始本地部署..."
    
    # 检查uv是否安装
    if ! command_exists uv; then
        echo "❌ 未找到uv包管理器，请先安装：pip install uv"
        exit 1
    fi
    
    # 检查Python版本
    python_version=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1-2)
    if [[ "$(printf '%s\n' "3.13" "$python_version" | sort -V | head -n1)" != "3.13" ]]; then
        echo "⚠️  建议使用Python 3.13+，当前版本：$python_version"
    fi
    
    # 安装依赖
    echo "🔄 安装项目依赖..."
    uv sync
    
    # 启动应用
    echo "🎉 启动财务分析系统..."
    uv run streamlit run main.py --server.headless true --server.port 8501
}

# Docker部署
deploy_docker() {
    echo "🐳 开始Docker部署..."
    
    # 检查Docker是否安装
    if ! command_exists docker; then
        echo "❌ 未找到Docker，请先安装Docker"
        exit 1
    fi
    
    # 构建镜像
    echo "🔨 构建Docker镜像..."
    docker build -t financial-analyzer:latest .
    
    # 运行容器
    echo "🚀 启动Docker容器..."
    docker run -d \
        --name financial-analyzer \
        -p 8501:8501 \
        --restart unless-stopped \
        financial-analyzer:latest
    
    echo "✅ Docker容器已启动！"
    echo "📱 访问地址：http://localhost:8501"
    echo "🔍 查看日志：docker logs financial-analyzer"
    echo "⏹️  停止容器：docker stop financial-analyzer"
}

# 清理函数
cleanup() {
    echo "🗑️  清理Docker资源..."
    docker stop financial-analyzer 2>/dev/null || true
    docker rm financial-analyzer 2>/dev/null || true
    echo "✅ 清理完成"
}

# 显示帮助信息
show_help() {
    echo "使用方法："
    echo "  ./deploy.sh local    - 本地部署"
    echo "  ./deploy.sh docker   - Docker部署"
    echo "  ./deploy.sh cleanup  - 清理Docker资源"
    echo "  ./deploy.sh help     - 显示帮助信息"
    echo ""
    echo "系统要求："
    echo "  - Python 3.13+"
    echo "  - uv包管理器"
    echo "  - Docker（Docker部署时）"
}

# 主函数
main() {
    case "${1:-help}" in
        "local")
            deploy_local
            ;;
        "docker")
            deploy_docker
            ;;
        "cleanup")
            cleanup
            ;;
        "help"|*)
            show_help
            ;;
    esac
}

# 运行主函数
main "$@" 