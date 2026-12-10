import { unified } from "@astrojs/markdown-remark";
import { defineConfig } from "astro/config";
import sitemap from "@astrojs/sitemap";
import starlight from "@astrojs/starlight";
import starlightLinksValidator from "starlight-links-validator";
import remarkBaseLinks from "./plugins/remark-base-links.mjs";

const group = (pt, en, zh, items) => ({
  label: pt,
  translations: { en, "zh-CN": zh },
  items,
});

export default defineConfig({
  site: "https://pedromdev.github.io",
  base: "/openoju",
  markdown: {
    processor: unified({
      remarkPlugins: [[remarkBaseLinks, "/openoju"]],
    }),
  },
  integrations: [
    starlight({
      title: "OpenOju",
      description:
        "Plataforma self-hosted e open-source para revisar eventos de movimentação de câmeras de segurança.",
      defaultLocale: "root",
      locales: {
        root: { label: "Português (Brasil)", lang: "pt-BR" },
        en: { label: "English", lang: "en" },
        "zh-cn": { label: "简体中文", lang: "zh-CN" },
      },
      logo: {
        light: "./src/assets/brand/logo-mark-light.svg",
        dark: "./src/assets/brand/logo-mark.svg",
        alt: "OpenOju",
      },
      favicon: "/favicon.svg",
      social: [
        {
          icon: "github",
          label: "GitHub",
          href: "https://github.com/pedromdev/openoju",
        },
      ],
      editLink: {
        baseUrl:
          "https://github.com/pedromdev/openoju/edit/main/website/",
      },
      plugins: [starlightLinksValidator({ errorOnRelativeLinks: false })],
      customCss: ["./src/styles/custom.css"],
      head: [
        {
          tag: "meta",
          attrs: {
            property: "og:image",
            content: "https://pedromdev.github.io/openoju/og.png",
          },
        },
        {
          tag: "meta",
          attrs: { name: "twitter:card", content: "summary_large_image" },
        },
      ],
      sidebar: [
        {
          label: "Início",
          translations: { en: "Home", "zh-CN": "首页" },
          link: "/",
        },
        group("Começar", "Get started", "开始使用", [
          "getting-started/overview",
          "getting-started/quickstart",
          "getting-started/initial-setup",
        ]),
        group("Guia do usuário", "User guide", "用户指南", [
          "user-guide/videos",
          "user-guide/events",
          "user-guide/camera-profiles",
          "user-guide/administration",
          "user-guide/privacy",
        ]),
        group("Operação", "Operations", "运维", [
          "operations/deployment",
          "operations/kubernetes",
          "operations/backup",
          "operations/upgrade",
          "operations/validation",
          "operations/local-compose",
        ]),
        group("Provisionamento", "Provisioning", "部署配置", [
          "provisioning/overview",
          "provisioning/wizard",
          "provisioning/credentials",
          "provisioning/aws",
          "provisioning/gcp",
          "provisioning/azure",
          "provisioning/magalu",
          "provisioning/on-premises",
          "provisioning/verification",
        ]),
        group("Segurança e LGPD", "Security and LGPD", "安全与 LGPD", [
          "security/overview",
          "security/lgpd-checklist",
          "security/marco-civil",
          "security/ropa",
          "security/ripd",
          "security/dpa",
          "security/retention",
          "security/incident-response",
          "security/subprocessors",
          "security/templates",
        ]),
        group("Referência", "Reference", "参考", [
          "reference/environment",
          "reference/webhooks",
          "reference/api",
          "reference/architecture",
        ]),
        group("Desenvolvimento", "Development", "开发", [
          "development/contributing",
          "development/testing",
        ]),
        group("Projeto", "Project", "项目", [
          "project/changelog",
          "project/license",
          "project/brand",
        ]),
      ],
    }),
    sitemap(),
  ],
});
