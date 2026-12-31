# SPDX-License-Identifier: MIT
include $(TOPDIR)/rules.mk
PKG_NAME:=midea-bridge
include $(CURDIR)/version.mk
PKG_LICENSE:=MIT
include $(INCLUDE_DIR)/package.mk

define Package/midea-bridge
  SECTION:=net
  CATEGORY:=Network
  TITLE:=Midea LAN to Bemfa MQTT bridge
  PKGARCH:=all
  DEPENDS:=+jsonfilter +python3 +python3-cryptodome +python3-paho-mqtt +python3-typing-extensions
endef

define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
	tar -xzf ./files/runtime.tar.gz -C $(PKG_BUILD_DIR)
endef

define Build/Configure
endef

define Build/Compile
endef

define Package/midea-bridge/install
	$(INSTALL_DIR) $(1)/usr/lib/midea-bridge $(1)/etc/midea-bridge $(1)/etc/init.d $(1)/lib/upgrade/keep.d
	$(CP) $(PKG_BUILD_DIR)/midealan $(1)/usr/lib/midea-bridge/
	$(INSTALL_DATA) $(PKG_BUILD_DIR)/bridge.py $(PKG_BUILD_DIR)/LICENSE $(1)/usr/lib/midea-bridge/
	$(INSTALL_DATA) ./files/config.example.json $(1)/etc/midea-bridge/
	$(INSTALL_BIN) ./files/midea-bridge.init $(1)/etc/init.d/midea-bridge
	$(INSTALL_DATA) ./files/midea-bridge.keep $(1)/lib/upgrade/keep.d/midea-bridge
endef

$(eval $(call BuildPackage,midea-bridge))
