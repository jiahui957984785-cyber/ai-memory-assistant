#!/bin/bash
# AI助手系统 - 一键部署脚本

set -e

echo "=================================="
echo "  AI助手系统 - Docker部署脚本"
echo "=================================="

# 颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查Docker
check_docker() {
    echo -e "\n${YELLOW}[1/5] 检查Docker...${NC}"
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}错误: Docker未安装${NC}"
        echo "请先安装 Docker: https://docs.docker.com/get-docker/"
        exit 1
    fi
    if ! command -v docker-compose &> /dev/null; then
        echo -e "${RED}错误: Docker Compose未安装${NC}"
        echo "请先安装 Docker Compose"
        exit 1
    fi
    echo -e "${GREEN}✓ Docker 已就绪${NC}"
}

# 检查.env文件
check_env() {
    echo -e "\n${YELLOW}[2/5] 检查配置文件...${NC}"
    if [ ! -f .env ]; then
        if [ -f .env.example ]; then
            echo "创建 .env 文件..."
            cp .env.example .env
            echo -e "${YELLOW}请编辑 .env 文件填入你的 OpenAI API Key${NC}"
            exit 1
        fi
    fi
    
    if ! grep -q "OPENAI_API_KEY=sk-" .env 2>/dev/null; then
        echo -e "${RED}错误: 请在 .env 文件中填入有效的 OPENAI_API_KEY${NC}"
        exit 1
    fi
    echo -e "${GREEN}✓ 配置检查通过${NC}"
}

# 构建镜像
build() {
    echo -e "\n${YELLOW}[3/5] 构建Docker镜像...${NC}"
    docker-compose build
    echo -e "${GREEN}✓ 镜像构建完成${NC}"
}

# 启动服务
start() {
    echo -e "\n${YELLOW}[4/5] 启动服务...${NC}"
    docker-compose up -d
    
    echo -e "\n${GREEN}✓ 服务启动成功！${NC}"
    echo -e "\n服务地址:"
    echo "  - AI助手: http://localhost:3000"
    echo "  - Redis: localhost:6379"
    echo "  - Redis管理界面: http://localhost:8081 (可选)"
}

# 显示状态
show_status() {
    echo -e "\n${YELLOW}[5/5] 服务状态:${NC}"
    docker-compose ps
    
    echo -e "\n${GREEN}=================================="
    echo "  部署完成！"
    echo "==================================${NC}"
    
    echo -e "\n常用命令:"
    echo "  查看日志: docker-compose logs -f"
    echo "  停止服务: docker-compose down"
    echo "  重启服务: docker-compose restart"
    echo "  更新代码: docker-compose pull && docker-compose up -d"
}

# 主流程
main() {
    check_docker
    check_env
    build
    start
    show_status
}

# 命令行参数
case "${1:-}" in
    start)
        docker-compose up -d
        docker-compose ps
        ;;
    stop)
        docker-compose down
        ;;
    restart)
        docker-compose restart
        ;;
    logs)
        docker-compose logs -f
        ;;
    status)
        docker-compose ps
        ;;
    rebuild)
        docker-compose build --no-cache && docker-compose up -d
        ;;
    *)
        main
        ;;
esac
