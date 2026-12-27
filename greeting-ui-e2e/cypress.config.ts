import {defineConfig} from "cypress";
import {addCucumberPreprocessorPlugin} from "@badeball/cypress-cucumber-preprocessor";
import createBundler from "@bahmutov/cypress-esbuild-preprocessor";
import createEsbuildPlugin from "@badeball/cypress-cucumber-preprocessor/esbuild";

export default defineConfig({
    reporter: "mocha-junit-reporter",
    reporterOptions: {
        mochaFile: "results/junit-[hash].xml",
        toConsole: true,
    },
  // Name statistics are not implemented by the stats service nor shown by the UI yet.
  env: {tags: "not @name-stats"},
  e2e: {
    specPattern: "../bdd/**/*.feature",
    async setupNodeEvents(
        on: Cypress.PluginEvents,
        config: Cypress.PluginConfigOptions
    ): Promise<Cypress.PluginConfigOptions> {
      // This is required for the preprocessor to be able to generate JSON reports after each run, and more,
      await addCucumberPreprocessorPlugin(on, config);

      on(
          "file:preprocessor",
          createBundler({
            plugins: [createEsbuildPlugin(config)],
          })
      );

      // Make sure to return the config object as it might have been modified by the plugin.
      return config;
    },
  },
});
