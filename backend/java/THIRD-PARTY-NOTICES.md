# Third-party notices

The third-party works in what `backend/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `backend/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update backend`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| `ch.qos.logback:logback-classic` | 1.6.6 | [EPL-2.0](https://www.eclipse.org/legal/epl-v20.html), [LGPL-2.1-only](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html) | QOS.ch (named in the POM) |
| `ch.qos.logback:logback-core` | 1.6.6 | [EPL-2.0](https://www.eclipse.org/legal/epl-v20.html), [LGPL-2.1-only](https://www.gnu.org/licenses/old-licenses/lgpl-2.1.html) | QOS.ch (named in the POM) |
| `com.fasterxml.jackson.core:jackson-annotations` | 2.21 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 2007-, Tatu Saloranta (tatu.saloranta@iki.fi) |
| `commons-logging:commons-logging` | 1.4.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 2001-2026 The Apache Software Foundation |
| `io.micrometer:micrometer-commons` | 1.18.0 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright (c) 2017-Present VMware, Inc. All Rights Reserved. |
| `io.micrometer:micrometer-observation` | 1.18.0 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright (c) 2017-Present VMware, Inc. All Rights Reserved. |
| `jakarta.annotation:jakarta.annotation-api` | 3.0.0 | [EPL-2.0](https://www.eclipse.org/legal/epl-2.0), [GPL-2.0-only WITH Classpath-exception-2.0](https://www.gnu.org/software/classpath/license.html) | Oracle Corp. (named in the POM) |
| `org.apache.logging.log4j:log4j-api` | 2.26.1 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 1999-2026 The Apache Software Foundation |
| `org.apache.logging.log4j:log4j-to-slf4j` | 2.26.1 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 1999-2026 The Apache Software Foundation |
| `org.apache.tomcat.embed:tomcat-embed-core` | 11.0.27 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 1999-2026 The Apache Software Foundation |
| `org.apache.tomcat.embed:tomcat-embed-el` | 11.0.27 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 1999-2026 The Apache Software Foundation |
| `org.apache.tomcat.embed:tomcat-embed-websocket` | 11.0.27 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 1999-2026 The Apache Software Foundation |
| `org.jspecify:jspecify` | 1.0.1 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Kevin Bourrillion, Google (named in the POM) |
| `org.slf4j:jul-to-slf4j` | 2.0.20 | [MIT](https://opensource.org/license/mit) | Copyright (c) 2004-2022 QOS.ch Sarl (Switzerland) |
| `org.slf4j:slf4j-api` | 2.0.20 | [MIT](https://opensource.org/license/mit) | Copyright (c) 2004-2023 QOS.ch |
| `org.springframework.boot:spring-boot` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-autoconfigure` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-http-converter` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-jackson` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-servlet` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-starter` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-starter-jackson` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-starter-logging` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-starter-tomcat` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-starter-tomcat-runtime` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-starter-webmvc` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-tomcat` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-web-server` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework.boot:spring-boot-webmvc` | 4.2.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2012-2026 VMware, Inc. |
| `org.springframework:spring-aop` | 7.1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2000-2011 INRIA, France Telecom; Copyright (c) 1999-2009, OW2 Consortium &lt;https://www.ow2.org/&gt;; Copyright 2006-2026 Joe Walnes, Henri Tremblay, Leonardo Mesquita; more in its files below |
| `org.springframework:spring-beans` | 7.1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2000-2011 INRIA, France Telecom; Copyright (c) 1999-2009, OW2 Consortium &lt;https://www.ow2.org/&gt;; Copyright 2006-2026 Joe Walnes, Henri Tremblay, Leonardo Mesquita; more in its files below |
| `org.springframework:spring-context` | 7.1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2000-2011 INRIA, France Telecom; Copyright (c) 1999-2009, OW2 Consortium &lt;https://www.ow2.org/&gt;; Copyright 2006-2026 Joe Walnes, Henri Tremblay, Leonardo Mesquita; more in its files below |
| `org.springframework:spring-core` | 7.1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2000-2011 INRIA, France Telecom; Copyright (c) 1999-2009, OW2 Consortium &lt;https://www.ow2.org/&gt;; Copyright 2006-2026 Joe Walnes, Henri Tremblay, Leonardo Mesquita; more in its files below |
| `org.springframework:spring-expression` | 7.1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2000-2011 INRIA, France Telecom; Copyright (c) 1999-2009, OW2 Consortium &lt;https://www.ow2.org/&gt;; Copyright 2006-2026 Joe Walnes, Henri Tremblay, Leonardo Mesquita; more in its files below |
| `org.springframework:spring-web` | 7.1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2000-2011 INRIA, France Telecom; Copyright (c) 1999-2009, OW2 Consortium &lt;https://www.ow2.org/&gt;; Copyright 2006-2026 Joe Walnes, Henri Tremblay, Leonardo Mesquita; more in its files below |
| `org.springframework:spring-webmvc` | 7.1.0 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0) | Copyright (c) 2000-2011 INRIA, France Telecom; Copyright (c) 1999-2009, OW2 Consortium &lt;https://www.ow2.org/&gt;; Copyright 2006-2026 Joe Walnes, Henri Tremblay, Leonardo Mesquita; more in its files below |
| `org.yaml:snakeyaml` | 2.7 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Andrey Somov, Alexander Maslov (named in the POM) |
| `tools.jackson.core:jackson-core` | 3.1.8 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 2007-, Tatu Saloranta (tatu.saloranta@iki.fi); Copyright © 2023 Werner Randelshofer, Switzerland. MIT License.; Copyright 2018-2020 Raffaello Giulietti |
| `tools.jackson.core:jackson-databind` | 3.1.8 | [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.txt) | Copyright 2007-, Tatu Saloranta (tatu.saloranta@iki.fi) |
| Spring Boot's launcher (spring-boot-loader), which spring-boot-maven-plugin puts into the executable jar | the Spring Boot release of pom.xml's parent | Apache-2.0 | VMware, Inc.: see org.springframework.boot:spring-boot's NOTICE file |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| Apache-2.0 | [third-party-licenses/Apache-2.0.txt](third-party-licenses/Apache-2.0.txt) |
| Classpath-exception-2.0 | [third-party-licenses/Classpath-exception-2.0.txt](third-party-licenses/Classpath-exception-2.0.txt) |
| EPL-2.0 | [third-party-licenses/EPL-2.0.txt](third-party-licenses/EPL-2.0.txt) |
| GPL-2.0-only | [third-party-licenses/GPL-2.0-only.txt](third-party-licenses/GPL-2.0-only.txt) |
| LGPL-2.1-only | [third-party-licenses/LGPL-2.1-only.txt](third-party-licenses/LGPL-2.1-only.txt) |
| MIT | [third-party-licenses/MIT.txt](third-party-licenses/MIT.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| `com.fasterxml.jackson.core:jackson-annotations` | `META-INF/LICENSE` | [third-party-licenses/com.fasterxml.jackson.core/jackson-annotations@2.21/LICENSE](third-party-licenses/com.fasterxml.jackson.core/jackson-annotations@2.21/LICENSE) |
| `commons-logging:commons-logging` | `META-INF/LICENSE.txt` | [third-party-licenses/commons-logging/commons-logging@1.4.0/LICENSE.txt](third-party-licenses/commons-logging/commons-logging@1.4.0/LICENSE.txt) |
| `io.micrometer:micrometer-commons` | `META-INF/LICENSE` | [third-party-licenses/io.micrometer/micrometer-commons@1.18.0/LICENSE](third-party-licenses/io.micrometer/micrometer-commons@1.18.0/LICENSE) |
| `io.micrometer:micrometer-observation` | `META-INF/LICENSE` | [third-party-licenses/io.micrometer/micrometer-observation@1.18.0/LICENSE](third-party-licenses/io.micrometer/micrometer-observation@1.18.0/LICENSE) |
| `jakarta.annotation:jakarta.annotation-api` | `META-INF/LICENSE.md` | [third-party-licenses/jakarta.annotation/jakarta.annotation-api@3.0.0/LICENSE.md](third-party-licenses/jakarta.annotation/jakarta.annotation-api@3.0.0/LICENSE.md) |
| `org.apache.logging.log4j:log4j-api` | `META-INF/LICENSE` | [third-party-licenses/org.apache.logging.log4j/log4j-api@2.26.1/LICENSE](third-party-licenses/org.apache.logging.log4j/log4j-api@2.26.1/LICENSE) |
| `org.apache.logging.log4j:log4j-to-slf4j` | `META-INF/LICENSE` | [third-party-licenses/org.apache.logging.log4j/log4j-to-slf4j@2.26.1/LICENSE](third-party-licenses/org.apache.logging.log4j/log4j-to-slf4j@2.26.1/LICENSE) |
| `org.apache.tomcat.embed:tomcat-embed-core` | `META-INF/LICENSE` | [third-party-licenses/org.apache.tomcat.embed/tomcat-embed-core@11.0.27/LICENSE](third-party-licenses/org.apache.tomcat.embed/tomcat-embed-core@11.0.27/LICENSE) |
| `org.apache.tomcat.embed:tomcat-embed-el` | `META-INF/LICENSE` | [third-party-licenses/org.apache.tomcat.embed/tomcat-embed-el@11.0.27/LICENSE](third-party-licenses/org.apache.tomcat.embed/tomcat-embed-el@11.0.27/LICENSE) |
| `org.apache.tomcat.embed:tomcat-embed-websocket` | `META-INF/LICENSE` | [third-party-licenses/org.apache.tomcat.embed/tomcat-embed-websocket@11.0.27/LICENSE](third-party-licenses/org.apache.tomcat.embed/tomcat-embed-websocket@11.0.27/LICENSE) |
| `org.slf4j:jul-to-slf4j` | `META-INF/LICENSE.txt` | [third-party-licenses/org.slf4j/jul-to-slf4j@2.0.20/LICENSE.txt](third-party-licenses/org.slf4j/jul-to-slf4j@2.0.20/LICENSE.txt) |
| `org.slf4j:slf4j-api` | `META-INF/LICENSE.txt` | [third-party-licenses/org.slf4j/slf4j-api@2.0.20/LICENSE.txt](third-party-licenses/org.slf4j/slf4j-api@2.0.20/LICENSE.txt) |
| `org.springframework.boot:spring-boot` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-autoconfigure` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-autoconfigure@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-autoconfigure@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-http-converter` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-http-converter@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-http-converter@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-jackson` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-jackson@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-jackson@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-servlet` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-servlet@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-servlet@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-starter` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-starter@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-starter@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-starter-jackson` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-starter-jackson@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-starter-jackson@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-starter-logging` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-starter-logging@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-starter-logging@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-starter-tomcat` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-starter-tomcat@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-starter-tomcat@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-starter-tomcat-runtime` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-starter-tomcat-runtime@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-starter-tomcat-runtime@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-starter-webmvc` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-starter-webmvc@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-starter-webmvc@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-tomcat` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-tomcat@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-tomcat@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-web-server` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-web-server@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-web-server@4.2.0/LICENSE.txt) |
| `org.springframework.boot:spring-boot-webmvc` | `META-INF/LICENSE.txt` | [third-party-licenses/org.springframework.boot/spring-boot-webmvc@4.2.0/LICENSE.txt](third-party-licenses/org.springframework.boot/spring-boot-webmvc@4.2.0/LICENSE.txt) |
| `org.springframework:spring-aop` | `META-INF/license.txt` | [third-party-licenses/org.springframework/spring-aop@7.1.0/license.txt](third-party-licenses/org.springframework/spring-aop@7.1.0/license.txt) |
| `org.springframework:spring-beans` | `META-INF/license.txt` | [third-party-licenses/org.springframework/spring-beans@7.1.0/license.txt](third-party-licenses/org.springframework/spring-beans@7.1.0/license.txt) |
| `org.springframework:spring-context` | `META-INF/license.txt` | [third-party-licenses/org.springframework/spring-context@7.1.0/license.txt](third-party-licenses/org.springframework/spring-context@7.1.0/license.txt) |
| `org.springframework:spring-core` | `META-INF/license.txt` | [third-party-licenses/org.springframework/spring-core@7.1.0/license.txt](third-party-licenses/org.springframework/spring-core@7.1.0/license.txt) |
| `org.springframework:spring-expression` | `META-INF/license.txt` | [third-party-licenses/org.springframework/spring-expression@7.1.0/license.txt](third-party-licenses/org.springframework/spring-expression@7.1.0/license.txt) |
| `org.springframework:spring-web` | `META-INF/license.txt` | [third-party-licenses/org.springframework/spring-web@7.1.0/license.txt](third-party-licenses/org.springframework/spring-web@7.1.0/license.txt) |
| `org.springframework:spring-webmvc` | `META-INF/license.txt` | [third-party-licenses/org.springframework/spring-webmvc@7.1.0/license.txt](third-party-licenses/org.springframework/spring-webmvc@7.1.0/license.txt) |
| `tools.jackson.core:jackson-core` | `META-INF/FastDoubleParser-LICENSE` | [third-party-licenses/tools.jackson.core/jackson-core@3.1.8/FastDoubleParser-LICENSE](third-party-licenses/tools.jackson.core/jackson-core@3.1.8/FastDoubleParser-LICENSE) |
| `tools.jackson.core:jackson-core` | `META-INF/FastDoubleParser-ThirdParty-LICENSE` | [third-party-licenses/tools.jackson.core/jackson-core@3.1.8/FastDoubleParser-ThirdParty-LICENSE](third-party-licenses/tools.jackson.core/jackson-core@3.1.8/FastDoubleParser-ThirdParty-LICENSE) |
| `tools.jackson.core:jackson-core` | `META-INF/LICENSE` | [third-party-licenses/tools.jackson.core/jackson-core@3.1.8/LICENSE](third-party-licenses/tools.jackson.core/jackson-core@3.1.8/LICENSE) |
| `tools.jackson.core:jackson-core` | `META-INF/Schubfach-LICENSE` | [third-party-licenses/tools.jackson.core/jackson-core@3.1.8/Schubfach-LICENSE](third-party-licenses/tools.jackson.core/jackson-core@3.1.8/Schubfach-LICENSE) |
| `tools.jackson.core:jackson-databind` | `META-INF/LICENSE` | [third-party-licenses/tools.jackson.core/jackson-databind@3.1.8/LICENSE](third-party-licenses/tools.jackson.core/jackson-databind@3.1.8/LICENSE) |

## NOTICE files

Each package's NOTICE file, unchanged.

### `com.fasterxml.jackson.core:jackson-annotations` 2.21: `META-INF/NOTICE`

~~~~text
# Jackson JSON processor

Jackson is a high-performance, Free/Open Source JSON processing library.
It was originally written by Tatu Saloranta (tatu.saloranta@iki.fi), and has
been in development since 2007.
It is currently developed by a community of developers.

## Copyright

Copyright 2007-, Tatu Saloranta (tatu.saloranta@iki.fi)

## Licensing

Jackson 2.x core and extension components are licensed under Apache License 2.0
To find the details that apply to this artifact see the accompanying LICENSE file.

## Credits

A list of contributors may be found from CREDITS(-2.x) file, which is included
in some artifacts (usually source distributions); but is always available
from the source code management (SCM) system project uses.
~~~~

### `commons-logging:commons-logging` 1.4.0: `META-INF/NOTICE.txt`

~~~~text
Apache Commons Logging
Copyright 2001-2026 The Apache Software Foundation

This product includes software developed at
The Apache Software Foundation (https://www.apache.org/).
~~~~

### `io.micrometer:micrometer-commons` 1.18.0: `META-INF/NOTICE`

~~~~text
Micrometer

Copyright (c) 2017-Present VMware, Inc. All Rights Reserved.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

   https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

-------------------------------------------------------------------------------

This product contains a modified portion of 'io.netty.util.internal.logging',
in the Netty/Common library distributed by The Netty Project:

  * Copyright 2013 The Netty Project
  * License: Apache License v2.0
  * Homepage: https://netty.io

This product contains a modified portion of 'StringUtils.isBlank()',
in the Commons Lang library distributed by The Apache Software Foundation:

  * Copyright 2001-2019 The Apache Software Foundation
  * License: Apache License v2.0
  * Homepage: https://commons.apache.org/proper/commons-lang/

This product contains a modified portion of 'JsonUtf8Writer',
in the Moshi library distributed by Square, Inc:

  * Copyright 2010 Google Inc.
  * License: Apache License v2.0
  * Homepage: https://github.com/square/moshi

This product contains a modified portion of the 'org.springframework.lang'
package in the Spring Framework library, distributed by VMware, Inc:

  * Copyright 2002-2019 the original author or authors.
  * License: Apache License v2.0
  * Homepage: https://spring.io/projects/spring-framework
~~~~

### `io.micrometer:micrometer-observation` 1.18.0: `META-INF/NOTICE`

~~~~text
Micrometer

Copyright (c) 2017-Present VMware, Inc. All Rights Reserved.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

   https://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

-------------------------------------------------------------------------------

This product contains a modified portion of 'io.netty.util.internal.logging',
in the Netty/Common library distributed by The Netty Project:

  * Copyright 2013 The Netty Project
  * License: Apache License v2.0
  * Homepage: https://netty.io

This product contains a modified portion of 'StringUtils.isBlank()',
in the Commons Lang library distributed by The Apache Software Foundation:

  * Copyright 2001-2019 The Apache Software Foundation
  * License: Apache License v2.0
  * Homepage: https://commons.apache.org/proper/commons-lang/

This product contains a modified portion of 'JsonUtf8Writer',
in the Moshi library distributed by Square, Inc:

  * Copyright 2010 Google Inc.
  * License: Apache License v2.0
  * Homepage: https://github.com/square/moshi

This product contains a modified portion of the 'org.springframework.lang'
package in the Spring Framework library, distributed by VMware, Inc:

  * Copyright 2002-2019 the original author or authors.
  * License: Apache License v2.0
  * Homepage: https://spring.io/projects/spring-framework
~~~~

### `jakarta.annotation:jakarta.annotation-api` 3.0.0: `META-INF/NOTICE.md`

~~~~text
# Notices for Jakarta Annotations

This content is produced and maintained by the Jakarta Annotations project.

* Project home: https://projects.eclipse.org/projects/ee4j.ca

## Trademarks

Jakarta Annotations™ is a trademark of the Eclipse Foundation.

## Copyright

All content is the property of the respective authors or their employers. For
more information regarding authorship of content, please consult the listed
source code repository logs.

## Declared Project Licenses

This program and the accompanying materials are made available under the terms
of the Eclipse Public License v. 2.0 which is available at
https://www.eclipse.org/legal/epl-2.0. This Source Code may also be made
available under the following Secondary Licenses when the conditions for such
availability set forth in the Eclipse Public License v. 2.0 are satisfied:
GPL-2.0 with Classpath-exception-2.0 which is available at
https://openjdk.java.net/legal/gplv2+ce.html.

SPDX-License-Identifier: EPL-2.0 OR GPL-2.0-only with Classpath-exception-2.0

## Source Code

The project maintains the following source code repositories:

* https://github.com/jakartaee/common-annotations-api

## Cryptography

Content may contain encryption software. The country in which you are currently
may have restrictions on the import, possession, and use, and/or re-export to
another country, of encryption software. BEFORE using any encryption software,
please check the country's laws, regulations and policies concerning the import,
possession, or use, and re-export of encryption software, to see if this is
permitted.
~~~~

### `org.apache.logging.log4j:log4j-api` 2.26.1: `META-INF/NOTICE`

~~~~text
Apache Log4j API
Copyright 1999-2026 The Apache Software Foundation


This product includes software developed at
The Apache Software Foundation (http://www.apache.org/).
~~~~

### `org.apache.logging.log4j:log4j-to-slf4j` 2.26.1: `META-INF/NOTICE`

~~~~text
Log4j API to SLF4J Adapter
Copyright 1999-2026 The Apache Software Foundation


This product includes software developed at
The Apache Software Foundation (http://www.apache.org/).
~~~~

### `org.apache.tomcat.embed:tomcat-embed-core` 11.0.27: `META-INF/NOTICE`

~~~~text
Apache Tomcat
Copyright 1999-2026 The Apache Software Foundation

This product includes software developed at
The Apache Software Foundation (http://www.apache.org/).

The original XML Schemas for Java EE Deployment Descriptors:
 - javaee_5.xsd
 - javaee_web_services_1_2.xsd
 - javaee_web_services_client_1_2.xsd
 - javaee_6.xsd
 - javaee_web_services_1_3.xsd
 - javaee_web_services_client_1_3.xsd
 - jsp_2_2.xsd
 - web-app_3_0.xsd
 - web-common_3_0.xsd
 - web-fragment_3_0.xsd
 - javaee_7.xsd
 - javaee_web_services_1_4.xsd
 - javaee_web_services_client_1_4.xsd
 - jsp_2_3.xsd
 - web-app_3_1.xsd
 - web-common_3_1.xsd
 - web-fragment_3_1.xsd
 - javaee_8.xsd
 - web-app_4_0.xsd
 - web-common_4_0.xsd
 - web-fragment_4_0.xsd

may be obtained from:
http://www.oracle.com/webfolder/technetwork/jsc/xml/ns/javaee/index.html
~~~~

### `org.apache.tomcat.embed:tomcat-embed-el` 11.0.27: `META-INF/NOTICE`

~~~~text
Apache Tomcat
Copyright 1999-2026 The Apache Software Foundation

This product includes software developed at
The Apache Software Foundation (http://www.apache.org/).
~~~~

### `org.apache.tomcat.embed:tomcat-embed-websocket` 11.0.27: `META-INF/NOTICE`

~~~~text
Apache Tomcat
Copyright 1999-2026 The Apache Software Foundation

This product includes software developed at
The Apache Software Foundation (http://www.apache.org/).
~~~~

### `org.springframework.boot:spring-boot` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-autoconfigure` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-http-converter` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-jackson` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-servlet` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-starter` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-starter-jackson` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-starter-logging` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-starter-tomcat` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-starter-tomcat-runtime` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-starter-webmvc` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-tomcat` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-web-server` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework.boot:spring-boot-webmvc` 4.2.0: `META-INF/NOTICE.txt`

~~~~text
Spring Boot 4.2.0
Copyright (c) 2012-2026 VMware, Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.
~~~~

### `org.springframework:spring-aop` 7.1.0: `META-INF/notice.txt`

~~~~text
Spring Framework 7.1.0
Copyright (c) 2002-2026 Broadcom Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.

This product may include a number of subcomponents with separate
copyright notices and license terms. Your use of the source code for
these subcomponents is subject to the terms and conditions of the
subcomponent's license, as noted in the license.txt file.
~~~~

### `org.springframework:spring-beans` 7.1.0: `META-INF/notice.txt`

~~~~text
Spring Framework 7.1.0
Copyright (c) 2002-2026 Broadcom Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.

This product may include a number of subcomponents with separate
copyright notices and license terms. Your use of the source code for
these subcomponents is subject to the terms and conditions of the
subcomponent's license, as noted in the license.txt file.
~~~~

### `org.springframework:spring-context` 7.1.0: `META-INF/notice.txt`

~~~~text
Spring Framework 7.1.0
Copyright (c) 2002-2026 Broadcom Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.

This product may include a number of subcomponents with separate
copyright notices and license terms. Your use of the source code for
these subcomponents is subject to the terms and conditions of the
subcomponent's license, as noted in the license.txt file.
~~~~

### `org.springframework:spring-core` 7.1.0: `META-INF/notice.txt`

~~~~text
Spring Framework 7.1.0
Copyright (c) 2002-2026 Broadcom Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.

This product may include a number of subcomponents with separate
copyright notices and license terms. Your use of the source code for
these subcomponents is subject to the terms and conditions of the
subcomponent's license, as noted in the license.txt file.
~~~~

### `org.springframework:spring-expression` 7.1.0: `META-INF/notice.txt`

~~~~text
Spring Framework 7.1.0
Copyright (c) 2002-2026 Broadcom Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.

This product may include a number of subcomponents with separate
copyright notices and license terms. Your use of the source code for
these subcomponents is subject to the terms and conditions of the
subcomponent's license, as noted in the license.txt file.
~~~~

### `org.springframework:spring-web` 7.1.0: `META-INF/notice.txt`

~~~~text
Spring Framework 7.1.0
Copyright (c) 2002-2026 Broadcom Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.

This product may include a number of subcomponents with separate
copyright notices and license terms. Your use of the source code for
these subcomponents is subject to the terms and conditions of the
subcomponent's license, as noted in the license.txt file.
~~~~

### `org.springframework:spring-webmvc` 7.1.0: `META-INF/notice.txt`

~~~~text
Spring Framework 7.1.0
Copyright (c) 2002-2026 Broadcom Inc.

This product is licensed to you under the Apache License, Version 2.0
(the "License"). You may not use this product except in compliance with
the License.

This product may include a number of subcomponents with separate
copyright notices and license terms. Your use of the source code for
these subcomponents is subject to the terms and conditions of the
subcomponent's license, as noted in the license.txt file.
~~~~

### `tools.jackson.core:jackson-core` 3.1.8: `META-INF/NOTICE`

~~~~text
# Jackson JSON processor

Jackson is a high-performance, Free/Open Source JSON processing library.
It was originally written by Tatu Saloranta (tatu.saloranta@iki.fi), and has
been in development since 2007.
It is currently developed by a community of developers.

## Copyright

Copyright 2007-, Tatu Saloranta (tatu.saloranta@iki.fi)

## Licensing

Jackson 3.x core and extension components are licensed under Apache License 2.0
To find the details that apply to this artifact see the accompanying LICENSE file.

## Credits

A list of contributors may be found from CREDITS file, which is included
in some artifacts (usually source distributions); but is always available
from the source code management (SCM) system project uses.

## FastDoubleParser

jackson-core bundles a shaded copy of FastDoubleParser <https://github.com/wrandelshofer/FastDoubleParser>.
That code is available under an MIT license <https://github.com/wrandelshofer/FastDoubleParser/blob/main/LICENSE>
under the following copyright.

Copyright © 2023 Werner Randelshofer, Switzerland. MIT License.

See FastDoubleParser-LICENSE and also FastDoubleParser-ThirdParty-LICENSE for details of other source code
included in FastDoubleParser and the licenses and copyrights that apply to that code.

## Schubfach

jackson-core bundles a copy of the Schubfach number writing code <https://github.com/c4f7fcce9cb06515/Schubfach>.
That code is available under an MIT license <https://github.com/c4f7fcce9cb06515/Schubfach/blob/master/todec/LICENSE>
under the following copyright.

Copyright 2018-2020 Raffaello Giulietti

See Schubfach-LICENSE.
~~~~

### `tools.jackson.core:jackson-databind` 3.1.8: `META-INF/NOTICE`

~~~~text
# Jackson JSON processor

Jackson is a high-performance, Free/Open Source JSON processing library.
It was originally written by Tatu Saloranta (tatu.saloranta@iki.fi), and has
been in development since 2007.
It is currently developed by a community of developers.

## Copyright

Copyright 2007-, Tatu Saloranta (tatu.saloranta@iki.fi)

## Licensing

Jackson 3.x core and extension components are licensed under Apache License 2.0
To find the details that apply to this artifact see the accompanying LICENSE file.

## Credits

A list of contributors may be found from CREDITS file, which is included
in some artifacts (usually source distributions); but is always available
from the source code management (SCM) system project uses.
~~~~
