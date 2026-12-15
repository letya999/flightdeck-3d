# Security

A Flightdeck project includes executable JavaScript in `show.js` and may include scene modules. Build, rehearse, and open decks from sources you trust. The player runs offline and restricts network loads with a content security policy. That policy does not make a deck an isolated environment for untrusted code.

Review the editable project before sharing its HTML. The bundle includes speaker notes, source annotations, credits, and embedded assets. Keep private material in a separate, local presentation directory.

## Report a vulnerability

Use GitHub's private **Report a vulnerability** form in the repository's **Security** tab if it is enabled. Otherwise contact the maintainer privately through the channel where you obtained the project. Include the affected revision, environment, observed impact, and a minimal reproduction with synthetic data. Keep credentials, private decks, and exploit details out of public issues.
